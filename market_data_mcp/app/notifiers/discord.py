import httpx
from ...config import settings

async def send_discord(text: str) -> bool:
    if not settings.DISCORD_ENABLED:
        print(f"[Discord] disabled")
        return False
    webhook = settings.DISCORD_WEBHOOK_URL
    if not webhook:
        print("[Discord] missing webhook URL")
        return False
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.post(webhook, json={"content": text})
            if r.status_code != 204:  # Discord returns 204 on success
                print(f"[Discord] send failed: {r.status_code} {r.text}")
                return False
            return True
    except Exception as e:
        print(f"[Discord] error: {e}")
        return False
