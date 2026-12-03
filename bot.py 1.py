import os
import re
import httpx
from fastapi import FastAPI, Request, Response
from agentphone import construct_event, WebhookVerificationError

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]      # token from BotFather
OWNER_CHAT_ID = os.environ["OWNER_CHAT_ID"]        # your own Telegram chat id
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]      # AgentPhone webhook signing secret

app = FastAPI()


async def send_telegram(text: str):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    async with httpx.AsyncClient(timeout=15) as client:
        await client.post(url, json={"chat_id": OWNER_CHAT_ID, "text": text})


@app.post("/webhook")
async def webhook(request: Request):
    body = await request.body()
    sig = request.headers.get("X-Webhook-Signature", "")
    try:
        event = construct_event(body, sig, secret=WEBHOOK_SECRET)
    except WebhookVerificationError:
        return Response(status_code=403)

    if event.event == "agent.message":
        sender = event.data.from_number
        message = event.data.message or ""
        code = re.search(r"\b\d{3}[- ]?\d{3}\b|\b\d{4,8}\b", message)
        text = f"New SMS\nFrom: {sender}\n\n{message}"
        if code:
            text += f"\n\nOTP: {code.group(0)}"
        await send_telegram(text)
    else:
        # For calls or other events, forward the raw data so you can inspect it
        await send_telegram(f"Event: {event.event}\n{event.data}")

    return {"ok": True}


@app.get("/")
async def health():
    return {"status": "running"}
