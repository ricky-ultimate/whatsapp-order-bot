from app.models.order import Order, OrderStatus
from app.services.whatsapp import send_whatsapp_message

STATUS_MESSAGES = {
    OrderStatus.confirmed: "Your order #{order_id} has been confirmed. We are preparing it now.",
    OrderStatus.delivered: "Your order #{order_id} has been delivered. Thank you for your order.",
    OrderStatus.cancelled: "Your order #{order_id} has been cancelled. Contact us if you need help.",
}


async def notify_customer_status_change(order: Order) -> None:
    template = STATUS_MESSAGES.get(order.status)
    if not template:
        return
    message = template.format(order_id=order.id[:8].upper())
    await send_whatsapp_message(to=order.customer.phone, message=message)
