from fastapi import FastAPI, Request, Header, HTTPException
from .config import settings
from .telegram_handlers import handle_update

app = FastAPI()


@app.get("/")
async def root():
    return {"status": "ok", "service": "himalaya-ac-feedback"}


@app.post("/telegram/webhook")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
):
    # Проверяем секрет вебхука
    if x_telegram_bot_api_secret_token != settings.TELEGRAM_WEBHOOK_SECRET:
        raise HTTPException(status_code=403, detail="Invalid secret token")

    update_json = await request.json()
    await handle_update(update_json)
    return {"ok": True}