import httpx
from app.core.config import get_settings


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

async def handle_incoming_message(from_number: str, body: str, db) -> str:
    return '<?xml version="1.0" encoding="UTF-8"?><Response><Message>Bot coming soon.</Message></Response>'
