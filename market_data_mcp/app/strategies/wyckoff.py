import pandas as pd

def wyckoff_strategy(data: pd.DataFrame, rr: int = 3):
    """
    Simplified Wyckoff strategy:
    - Detect accumulation/distribution ranges
    - Identify spring (long) or upthrust (short)
    - Trade breakout with 1:3 RR
    """

    if data.empty:
        return {"signal": None, "reason": "No data"}

    high = float(data["High"].max())
    low = float(data["Low"].min())
    close = float(data["Close"].iloc[-1])
    volume = data["Volume"]

    avg_volume = volume.mean()

    # Check for potential spring (false breakdown, then recovery)
    if close > low and volume.iloc[-1] > avg_volume * 1.5:
        # breakout above resistance
        if close > high:
            risk = close - low
            target = close + (risk * rr)
            return {
                "signal": "LONG",
                "entry": close,
                "stop_loss": low,
                "target": target,
                "rr": rr,
                "phase": "Accumulation → Markup",
            }

    # Check for potential upthrust (false breakout, then rejection)
    if close < high and volume.iloc[-1] > avg_volume * 1.5:
        if close < low:
            risk = high - close
            target = close - (risk * rr)
            return {
                "signal": "SHORT",
                "entry": close,
                "stop_loss": high,
                "target": target,
                "rr": rr,
                "phase": "Distribution → Markdown",
            }

    return {"signal": None, "reason": "No Wyckoff pattern detected"}