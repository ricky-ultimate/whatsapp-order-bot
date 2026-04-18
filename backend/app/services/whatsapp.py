import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.config import get_settings
from app.models.business import Business


async def send_whatsapp_message(to: str, message: str) -> None:
    settings = get_settings()

    if not settings.twilio_account_sid:
        return

    url = f"https://api.twilio.com/2010-04-01/Accounts/{settings.twilio_account_sid}/Messages.json"

    async with httpx.AsyncClient() as client:
        await client.post(
            url,
            data={
                "From": settings.twilio_whatsapp_from,
                "To": to,
                "Body": message,
            },
            auth=(settings.twilio_account_sid, settings.twilio_auth_token),
        )


async def handle_incoming_message(from_number: str, body: str, db: AsyncSession) -> str:
    from app.services.bot.twiml import twiml_response
    from app.services.bot.handler import get_or_create_customer, get_or_create_session, dispatch

    result = await db.execute(select(Business).limit(1))
    business = result.scalar_one_or_none()

    if not business:
        return twiml_response("Service not configured yet.")

    customer = await get_or_create_customer(db, from_number, business)
    session = await get_or_create_session(db, customer, business)

    reply = await dispatch(body, session, customer, business, db)
    return twiml_response(reply)
