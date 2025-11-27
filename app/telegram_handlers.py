import logging
from typing import Any, Dict

import httpx

from app.config import telegram_api_url

# логгер для этого файла
logger = logging.getLogger(__name__)

# простое состояние диалога в памяти (по chat_id)
user_state: dict[int, str] = {}


async def send_message(chat_id: int | str, text: str) -> None:
    """Отправка обычного текстового сообщения в Telegram."""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                telegram_api_url("sendMessage"),
                json={
                    "chat_id": chat_id,
                    "text": text,
                    "parse_mode": "HTML",
                },
                timeout=10,
            )
        if resp.status_code != 200:
            logger.error(
                "Telegram sendMessage error: %s %s",
                resp.status_code,
                resp.text,
            )
    except Exception as e:
        logger.exception("Error while sending Telegram message: %s", e)


async def handle_update(update: Dict[str, Any]) -> None:
    """
    Базовая логика обработки апдейта от Telegram.

    Сейчас:
    - /start — приветствие
    - /job — запуск сценария отчёта
    - дальше 2 шага: локация и описание работ
    """
    message = update.get("message") or update.get("edited_message")
    if not message:
        logger.info("Update without message: %r", update)
        return

    chat = message.get("chat", {})
    chat_id = chat.get("id")
    if chat_id is None:
        logger.warning("Message without chat_id: %r", message)
        return

    text_raw: str = message.get("text") or ""
    # нормализуем текст
    text = text_raw.strip().lower()

    logger.info(
        "Incoming message from %s: raw=%r, norm=%r, state=%r",
        chat_id,
        text_raw,
        text,
        user_state.get(chat_id),
    )

    # --- /start ---
    if text == "/start":
        user_state[chat_id] = "idle"
        await send_message(
            chat_id,
            (
                "Привет! Я бот обратной связи для "
                "<b>Himalaya AC Cleaning & Maintenance</b> ❄️\n\n"
                "Чтобы оформить новый отчёт по объекту, напиши: <code>/job</code>"
            ),
        )
        return

    # --- /job ---
    if text == "/job":
        user_state[chat_id] = "await_location"
        await send_message(
            chat_id,
            "Окей, напиши, пожалуйста, <b>название объекта</b>:\n"
            "Например: <i>Billiard hall</i>, <i>Villa in JVC</i>, <i>Office in Business Bay</i>.",
        )
        return

    state = user_state.get(chat_id)

    # --- Шаг 1: ждём название объекта ---
    if state == "await_location":
        logger.info("Chat %s, location_name: %s", chat_id, text_raw)
        user_state[chat_id] = "await_notes"

        await send_message(
            chat_id,
            "Приняла ✅ Теперь коротко опиши, какие работы выполнили на объекте.",
        )
        return

    # --- Шаг 2: ждём описание работ ---
    if state == "await_notes":
        logger.info("Chat %s, raw_notes: %s", chat_id, text_raw)
        user_state[chat_id] = "idle"

        await send_message(
            chat_id,
            "Спасибо 🙌 Дальше здесь будем принимать фото ДО и ПОСЛЕ и делать красивый отчёт.\n"
            "На этом этапе я пока просто сохраняю текст. Фото добавим следующим шагом.",
        )
        return

    # --- Если state нет или текст непонятный ---
    await send_message(
        chat_id,
        (
            "Я пока не понял контекст 👀\n\n"
            "Напиши:\n"
            "• <code>/start</code> — начать сначала\n"
            "• <code>/job</code> — создать новый отчёт по объекту"
        ),
    )