import json
from typing import TypedDict


class CartItem(TypedDict):
    product_id: str
    name: str
    price: float
    quantity: int


def load_cart(session_json: str | None) -> list[CartItem]:
    if not session_json:
        return []
    return json.loads(session_json)


def save_cart(cart: list[CartItem]) -> str:
    return json.dumps(cart)


def add_item(cart: list[CartItem], product_id: str, name: str, price: float, qty: int) -> list[CartItem]:
    for item in cart:
        if item["product_id"] == product_id:
            item["quantity"] += qty
            return cart
    cart.append({"product_id": product_id, "name": name, "price": price, "quantity": qty})
    return cart


def remove_item(cart: list[CartItem], index: int) -> list[CartItem]:
    if 0 <= index < len(cart):
        cart.pop(index)
    return cart


def cart_total(cart: list[CartItem]) -> float:
    return sum(item["price"] * item["quantity"] for item in cart)


def format_cart(cart: list[CartItem]) -> str:
    if not cart:
        return "Your cart is empty."
    lines = []
    for i, item in enumerate(cart, 1):
        subtotal = item["price"] * item["quantity"]
        lines.append(f"{i}) {item['name']} x{item['quantity']} - N{subtotal:,.0f}")
    lines.append(f"\nTotal: N{cart_total(cart):,.0f}")
    return "\n".join(lines)
