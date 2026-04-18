from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.whatsapp import handle_incoming_message

router = APIRouter(prefix="/whatsapp", tags=["whatsapp"])


@router.post("/webhook")
async def whatsapp_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    form_data = await request.form()
    from_number = str(form_data.get("From", "")).strip()
    body = str(form_data.get("Body", "")).strip()

    if not from_number or not body:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing required fields")

    twiml = await handle_incoming_message(from_number=from_number, body=body, db=db)
    return Response(content=twiml, media_type="application/xml")
