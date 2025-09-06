import requests
from ...config import settings

def send_discord_alert(payload: dict, notify_when_no_signal: bool = False):
    url = settings.DISCORD_WEBHOOK_URL
    if not url:
        return

    result = payload.get("result", {})
    signal = result.get("signal")

    if not signal and not notify_when_no_signal:
        return

    content = f"**{payload['symbol']} Breakout Strategy**\n"
    if signal:
        content += (
            f"Signal: {signal}\n"
            f"Entry: {result['entry']}\n"
            f"Stop Loss: {result['stop_loss']}\n"
            f"Target: {result['target']}\n"
            f"RR: {result['rr']}\n"
        )
    else:
        content += f"No Signal: {result.get('reason', 'No breakout')}"

    requests.post(url, json={"content": content})
