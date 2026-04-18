import enum
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, func, Text, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class SessionState(str, enum.Enum):
    start = "START"
    browsing_products = "BROWSING_PRODUCTS"
    viewing_cart = "VIEWING_CART"
    checkout_address = "CHECKOUT_ADDRESS"
    checkout_phone = "CHECKOUT_PHONE"
    checkout_delivery_type = "CHECKOUT_DELIVERY_TYPE"
    confirm_order = "CONFIRM_ORDER"
    human_mode = "HUMAN_MODE"


class ChatSession(Base):
    __tablename__ = "chat_session"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customer.id", ondelete="CASCADE"), nullable=False)
    business_id: Mapped[str] = mapped_column(String(36), ForeignKey("business.id", ondelete="CASCADE"), nullable=False)
    state: Mapped[SessionState] = mapped_column(SAEnum(SessionState), default=SessionState.start, nullable=False)
    temp_cart_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    customer: Mapped["Customer"] = relationship(back_populates="chat_sessions")
