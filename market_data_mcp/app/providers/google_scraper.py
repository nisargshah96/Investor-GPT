import requests
import pandas as pd
from bs4 import BeautifulSoup

def fetch_google(symbol: str, interval: str, lookback: int) -> pd.DataFrame:
    url = f"https://www.google.com/finance/quote/{symbol}:NSE"
    resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    if resp.status_code != 200:
        raise ValueError(f"Google scrape error: {resp.status_code}")

    soup = BeautifulSoup(resp.text, "html.parser")
    price_el = soup.find("div", {"class": "YMlKec"})
    if not price_el:
        raise ValueError("No price found in Google page")

    price = float(price_el.text.replace("₹", "").replace(",", ""))

    # Fallback single-row DF
    df = pd.DataFrame(
        [{"Open": price, "High": price, "Low": price, "Close": price, "Volume": 0}],
        index=pd.date_range(end=pd.Timestamp.now(), periods=1, freq="T"),
    )
    return df.tail(lookback)
