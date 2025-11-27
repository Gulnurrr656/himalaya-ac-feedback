# app/whatsapp_client.py
import logging

logger = logging.getLogger(__name__)

async def send_whatsapp_text(phone: str, text: str) -> None:
    """
    ВРЕМЕННАЯ заглушка.
    Просто логируем, что как будто отправили WhatsApp-сообщение.
    """
    logger.info("FAKE WHATSAPP TEXT → %s : %s", phone, text)

async def send_whatsapp_media(phone: str, media_urls: list[str], caption: str | None = None) -> None:
    """
    Заглушка для отправки фото/медиа.
    """
    logger.info(
        "FAKE WHATSAPP MEDIA → %s : %s (caption=%s)",
        phone,
        media_urls,
        caption,
    )