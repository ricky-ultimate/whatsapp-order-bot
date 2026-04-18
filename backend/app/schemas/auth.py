from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class BusinessCreate(BaseModel):
    name: str
    phone: str
    email: EmailStr
    password: str


class BusinessResponse(BaseModel):
    id: str
    name: str
    phone: str
    email: str

    model_config = {"from_attributes": True}
