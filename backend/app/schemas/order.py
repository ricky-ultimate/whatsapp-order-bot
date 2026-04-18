from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from app.models.order import OrderStatus, DeliveryType


class OrderItemResponse(BaseModel):
    id: str
    product_id: Optional[str]
    quantity: int
    unit_price: float
    subtotal: float

    model_config = {"from_attributes": True}


class OrderListResponse(BaseModel):
    id: str
    customer_id: str
    status: OrderStatus
    delivery_type: DeliveryType
    total_amount: float
    created_at: datetime

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: str
    business_id: str
    customer_id: str
    status: OrderStatus
    delivery_type: DeliveryType
    delivery_address: Optional[str]
    total_amount: float
    created_at: datetime
    updated_at: datetime
    items: list[OrderItemResponse]

    model_config = {"from_attributes": True}


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
