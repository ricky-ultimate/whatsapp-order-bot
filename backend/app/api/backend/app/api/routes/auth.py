from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.models.business import Business
from app.schemas.auth import LoginRequest, TokenResponse, BusinessCreate, BusinessResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=BusinessResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: BusinessCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Business).where(Business.email == payload.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    business = Business(
        name=payload.name,
        phone=payload.phone,
        email=payload.email,
        password_hash=hash_password(payload.password),
    )
    db.add(business)
    await db.flush()
    return business


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Business).where(Business.email == payload.email))
    business = result.scalar_one_or_none()

    if not business or not verify_password(payload.password, business.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token(subject=business.id)
    return TokenResponse(access_token=token)
