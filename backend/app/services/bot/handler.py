import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.business import Business
from app.models.customer import Customer
from app.models.chat_session import ChatSession, SessionState
from app.models.order import Order, OrderItem, DeliveryType
from app.models.product import Product
from app.services.bot.cart import (
    load_cart, save_cart, add_item, remove_item, cart_total, format_cart,
)
from app.services.bot.twiml import twiml_response
from app.services.whatsapp import send_whatsapp_message


GLOBAL_COMMANDS = {"0", "menu", "hi", "hello", "start"}


async def get_or_create_customer(db: AsyncSession, phone: str, business: Business) -> Customer:
    result = await db.execute(
        select(Customer).where(Customer.phone == phone, Customer.business_id == business.id)
    )
    customer = result.scalar_one_or_none()
    if not customer:
        customer = Customer(phone=phone, business_id=business.id)
        db.add(customer)
        await db.flush()
    return customer


async def get_or_create_session(db: AsyncSession, customer: Customer, business: Business) -> ChatSession:
    result = await db.execute(
        select(ChatSession).where(
            ChatSession.customer_id == customer.id,
            ChatSession.business_id == business.id,
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        session = ChatSession(
            customer_id=customer.id,
            business_id=business.id,
            state=SessionState.start,
        )
        db.add(session)
        await db.flush()
    return session


def main_menu(business_name: str) -> str:
    return (
        f"Welcome to {business_name}!\n\n"
        "Reply with a number:\n"
        "1 - View Products\n"
        "2 - View Cart\n"
        "3 - Checkout\n"
        "4 - Talk to Agent"
    )


async def handle_start(body: str, session: ChatSession, business: Business, db: AsyncSession) -> str:
    if body in GLOBAL_COMMANDS or body == "1":
        return await handle_show_products(session, business, db)
    if body == "2":
        session.state = SessionState.viewing_cart
        return format_cart(load_cart(session.temp_cart_json)) + "\n\nReply 0 for menu."
    if body == "3":
        return await begin_checkout(session)
    if body == "4":
        session.state = SessionState.human_mode
        return "You will be connected to an agent shortly. Reply 0 to return to the menu."
    return main_menu(business.name)


async def handle_show_products(session: ChatSession, business: Business, db: AsyncSession) -> str:
    result = await db.execute(
        select(Product).where(
            Product.business_id == business.id,
            Product.is_available == True,
        ).order_by(Product.category, Product.name)
    )
    products = result.scalars().all()

    if not products:
        return "No products available right now. Reply 0 for menu."

    lines = ["Our menu:\n"]
    for i, p in enumerate(products, 1):
        category = f"[{p.category}] " if p.category else ""
        lines.append(f"{i}) {category}{p.name} - N{float(p.price):,.0f}")

    lines.append("\nReply with a product number to add to cart.")
    lines.append("Reply 0 for main menu.")

    session.state = SessionState.browsing_products
    session.temp_cart_json = session.temp_cart_json or save_cart([])

    product_ids = [str(p.id) for p in products]
    meta = json.loads(session.temp_cart_json) if session.temp_cart_json else {}
    if not isinstance(meta, dict) or "product_index" not in meta:
        index_data = {"product_index": product_ids, "cart": load_cart(session.temp_cart_json) if isinstance(meta, list) else []}
        session.temp_cart_json = json.dumps(index_data)

    return "\n".join(lines)


async def handle_browsing(body: str, session: ChatSession, business: Business, db: AsyncSession) -> str:
    if body in GLOBAL_COMMANDS:
        session.state = SessionState.start
        return main_menu(business.name)
    if body == "2":
        session.state = SessionState.viewing_cart
        data = json.loads(session.temp_cart_json or "{}")
        cart = data.get("cart", []) if isinstance(data, dict) else []
        return format_cart(cart) + "\n\nReply:\n1 - Keep shopping\n3 - Checkout\n0 - Main menu"
    if body == "3":
        return await begin_checkout(session)
    try:
        choice = int(body)
    except ValueError:
        return "Reply with a product number from the list, or 0 for the menu."

    data = json.loads(session.temp_cart_json or "{}")
    if not isinstance(data, dict):
        session.state = SessionState.start
        return main_menu(business.name)

    product_index: list[str] = data.get("product_index", [])
    cart = data.get("cart", [])

    if choice < 1 or choice > len(product_index):
        return f"Invalid choice. Pick a number between 1 and {len(product_index)}."

    product_id = product_index[choice - 1]
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()

    if not product or not product.is_available:
        return "That item is no longer available. Reply 0 for menu."

    cart = add_item(cart, str(product.id), product.name, float(product.price), 1)
    data["cart"] = cart
    session.temp_cart_json = json.dumps(data)

    return (
        f"Added: {product.name} - N{float(product.price):,.0f}\n\n"
        f"Cart total: N{cart_total(cart):,.0f}\n\n"
        "Reply:\n1 - Keep shopping\n2 - View cart\n3 - Checkout\n0 - Main menu"
    )


async def handle_viewing_cart(body: str, session: ChatSession, business: Business, db: AsyncSession) -> str:
    if body in GLOBAL_COMMANDS:
        session.state = SessionState.start
        return main_menu(business.name)

    data = json.loads(session.temp_cart_json or "{}")
    cart = data.get("cart", []) if isinstance(data, dict) else []

    if body == "1":
        return await handle_show_products(session, business, db)
    if body == "3":
        return await begin_checkout(session)

    if body.startswith("r"):
        try:
            idx = int(body[1:]) - 1
            cart = remove_item(cart, idx)
            if isinstance(data, dict):
                data["cart"] = cart
                session.temp_cart_json = json.dumps(data)
            return "Item removed.\n\n" + format_cart(cart) + "\n\nReply 0 for menu."
        except (ValueError, IndexError):
            pass

    return format_cart(cart) + "\n\nReply:\n1 - Keep shopping\n3 - Checkout\nR1, R2... to remove item\n0 - Main menu"


async def begin_checkout(session: ChatSession) -> str:
    data = json.loads(session.temp_cart_json or "{}")
    cart = data.get("cart", []) if isinstance(data, dict) else []

    if not cart:
        session.state = SessionState.start
        return "Your cart is empty. Add items first.\n\nReply 0 for menu."

    session.state = SessionState.checkout_delivery_type
    return "Delivery or Pickup?\n\n1 - Delivery\n2 - Pickup\n0 - Cancel"


async def handle_checkout_delivery(body: str, session: ChatSession) -> str:
    if body in GLOBAL_COMMANDS:
        session.state = SessionState.start
        return "Checkout cancelled. Reply 0 for menu."

    data = json.loads(session.temp_cart_json or "{}")
    if not isinstance(data, dict):
        data = {"cart": [], "product_index": []}

    if body == "1":
        data["delivery_type"] = "delivery"
        session.temp_cart_json = json.dumps(data)
        session.state = SessionState.checkout_address
        return "Please enter your delivery address:"

    if body == "2":
        data["delivery_type"] = "pickup"
        session.temp_cart_json = json.dumps(data)
        session.state = SessionState.confirm_order
        return await build_order_summary(data)

    return "Reply 1 for Delivery, 2 for Pickup, 0 to cancel."


async def handle_checkout_address(body: str, session: ChatSession) -> str:
    if body in GLOBAL_COMMANDS:
        session.state = SessionState.start
        return "Checkout cancelled. Reply 0 for menu."

    data = json.loads(session.temp_cart_json or "{}")
    if not isinstance(data, dict):
        session.state = SessionState.start
        return main_menu("")

    data["delivery_address"] = body
    session.temp_cart_json = json.dumps(data)
    session.state = SessionState.confirm_order
    return await build_order_summary(data)


async def build_order_summary(data: dict) -> str:
    cart = data.get("cart", [])
    delivery_type = data.get("delivery_type", "delivery")
    address = data.get("delivery_address", "Pickup")
    total = cart_total(cart)

    lines = ["Order Summary:\n"]
    lines.append(format_cart(cart))
    lines.append(f"\nDelivery: {delivery_type.title()}")
    if delivery_type == "delivery":
        lines.append(f"Address: {address}")
    lines.append(f"\nTotal: N{total:,.0f}")
    lines.append("\nReply:\n1 - Confirm order\n0 - Cancel")
    return "\n".join(lines)


async def handle_confirm_order(
    body: str,
    session: ChatSession,
    customer: Customer,
    business: Business,
    db: AsyncSession,
) -> str:
    if body in GLOBAL_COMMANDS or body != "1":
        session.state = SessionState.start
        session.temp_cart_json = None
        return "Order cancelled. Reply 0 for menu."

    data = json.loads(session.temp_cart_json or "{}")
    cart = data.get("cart", [])
    delivery_type_str = data.get("delivery_type", "delivery")
    delivery_address = data.get("delivery_address")

    if not cart:
        session.state = SessionState.start
        return "Something went wrong. Cart is empty. Reply 0 for menu."

    total = cart_total(cart)
    delivery_type = DeliveryType.delivery if delivery_type_str == "delivery" else DeliveryType.pickup

    order = Order(
        business_id=business.id,
        customer_id=customer.id,
        delivery_type=delivery_type,
        delivery_address=delivery_address,
        total_amount=total,
    )
    db.add(order)
    await db.flush()

    for item in cart:
        order_item = OrderItem(
            order_id=order.id,
            product_id=item["product_id"],
            quantity=item["quantity"],
            unit_price=item["price"],
            subtotal=item["price"] * item["quantity"],
        )
        db.add(order_item)

    session.state = SessionState.start
    session.temp_cart_json = None

    order_ref = order.id[:8].upper()

    await send_whatsapp_message(
        to=business.phone,
        message=(
            f"New order #{order_ref}\n"
            f"Customer: {customer.phone}\n"
            f"{format_cart(cart)}\n"
            f"Delivery: {delivery_type_str.title()}\n"
            f"Address: {delivery_address or 'Pickup'}"
        ),
    )

    return (
        f"Order confirmed!\n\n"
        f"Order ID: #{order_ref}\n"
        f"Total: N{total:,.0f}\n\n"
        "We will be in touch shortly. Reply 0 for menu."
    )


async def dispatch(
    body: str,
    session: ChatSession,
    customer: Customer,
    business: Business,
    db: AsyncSession,
) -> str:
    body = body.strip().lower()

    if session.state == SessionState.human_mode:
        if body in GLOBAL_COMMANDS:
            session.state = SessionState.start
            return main_menu(business.name)
        return "An agent will reply shortly. Reply 0 to return to the menu."

    if body in GLOBAL_COMMANDS and body != "1":
        session.state = SessionState.start
        return main_menu(business.name)

    match session.state:
        case SessionState.start:
            return await handle_start(body, session, business, db)
        case SessionState.browsing_products:
            return await handle_browsing(body, session, business, db)
        case SessionState.viewing_cart:
            return await handle_viewing_cart(body, session, business, db)
        case SessionState.checkout_delivery_type:
            return await handle_checkout_delivery(body, session)
        case SessionState.checkout_address:
            return await handle_checkout_address(body, session)
        case SessionState.confirm_order:
            return await handle_confirm_order(body, session, customer, business, db)
        case _:
            session.state = SessionState.start
            return main_menu(business.name)
