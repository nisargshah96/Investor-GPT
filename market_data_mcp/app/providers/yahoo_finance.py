import yfinance as yf
import pandas as pd

def fetch_yahoo(symbol: str, interval: str, lookback: int) -> pd.DataFrame:
    df = yf.download(symbol, period="7d", interval=interval)
    if df.empty:
        raise ValueError("Yahoo returned no data")
    return df.tail(lookback)
