from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class CustomerResponse(BaseModel):
    id: str
    business_id: str
    phone: str
    name: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
