# telegram_poller.py

import asyncio
import logging
from typing import Any, Dict

import httpx

from app.config import TELEGRAM_BOT_TOKEN, telegram_api_url
from app import telegram_handlers

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)


if not TELEGRAM_BOT_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is not set in .env")


async def delete_webhook() -> None:
    """
    На всякий случай отключаем вебхук,
    чтобы Telegram переключился на getUpdates.
    """
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                telegram_api_url("setWebhook"),
                json={"url": ""},
                timeout=10,
            )
        logger.info(
            "delete_webhook status=%s body=%s",
            resp.status_code,
            resp.text,
        )
    except Exception:
        logger.exception("Error while deleting webhook")


async def poll_updates() -> None:
    """
    Бесконечный цикл long polling через getUpdates.
    Каждое обновление отправляем в telegram_handlers.handle_update().
    """
    offset: int | None = None
    logger.info("Starting long polling...")

    while True:
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(
                    telegram_api_url("getUpdates"),
                    params={"timeout": 30, "offset": offset},
                    timeout=35,
                )

            data: Dict[str, Any] = resp.json()
            if not data.get("ok"):
                logger.error("getUpdates error: %s", data)
                await asyncio.sleep(5)
                continue

            updates = data.get("result", [])
            if updates:
                logger.info("Received %s updates", len(updates))

            for update in updates:
                offset = update["update_id"] + 1
                try:
                    await telegram_handlers.handle_update(update)
                except Exception:
                    logger.exception("Error in handle_update()")

        except Exception:
            logger.exception("Polling loop error")
            await asyncio.sleep(5)


async def main() -> None:
    await delete_webhook()
    await poll_updates()


if __name__ == "__main__":
    asyncio.run(main())