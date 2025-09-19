from fastapi import APIRouter, Body

router = APIRouter()

@router.post("/subscriptions/discord")
def create_discord_sub(webhook_url: str = Body(...), frequency_cron: str = Body("0 9 * * 1"), base_ccy: str = Body("TWD")):
    # TODO: 寫入 DB、APScheduler 任務
    return {"id": "stub-discord-1", "ok": True}

@router.post("/subscriptions/email")
def create_email_sub(email: str = Body(...), frequency_cron: str = Body("0 9 * * 1"), base_ccy: str = Body("TWD")):
    # TODO: 寫入 DB、建立 unsub_token、APScheduler 任務
    return {"id": "stub-email-1", "ok": True}
