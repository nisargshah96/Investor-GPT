import pandas as pd

def breakout_strategy(data: pd.DataFrame, rr: int = 3):
    """
    Simple breakout strategy:
    - Use high/low of lookback
    - If last close > high → LONG
    - If last close < low → SHORT
    """
    if data.empty:
        return {"signal": None, "reason": "No data"}

    today_high = data["High"].max()
    today_low = data["Low"].min()
    last_close = data["Close"].iloc[-1]

    if last_close > today_high:
        risk = last_close - today_high
        target = last_close + (risk * rr)
        return {
            "signal": "LONG",
            "entry": float(last_close),
            "stop_loss": float(today_high),
            "target": float(target),
            "rr": rr,
        }
    elif last_close < today_low:
        risk = today_low - last_close
        target = last_close - (risk * rr)
        return {
            "signal": "SHORT",
            "entry": float(last_close),
            "stop_loss": float(today_low),
            "target": float(target),
            "rr": rr,
        }

    return {"signal": None, "reason": "No breakout yet"}
