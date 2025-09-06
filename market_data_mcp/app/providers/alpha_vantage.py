import requests
import pandas as pd
from ...config import settings

def fetch_alpha_vantage(symbol: str, interval: str, lookback: int) -> pd.DataFrame:
    key = settings.ALPHA_VANTAGE_KEY
    if not key:
        raise ValueError("Alpha Vantage API key missing")

    url = (
        f"https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY"
        f"&symbol={symbol}&interval={interval}&apikey={key}&outputsize=compact"
    )
    resp = requests.get(url)
    data = resp.json()

    ts_key = f"Time Series ({interval})"
    if ts_key not in data:
        raise ValueError(f"Alpha Vantage error: {data}")

    df = pd.DataFrame.from_dict(data[ts_key], orient="index", dtype=float)
    df.index = pd.to_datetime(df.index)
    df = df.rename(
        columns={
            "1. open": "Open",
            "2. high": "High",
            "3. low": "Low",
            "4. close": "Close",
            "5. volume": "Volume",
        }
    )
    return df.tail(lookback)
