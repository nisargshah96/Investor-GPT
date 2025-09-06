from .providers.yahoo_finance import fetch_yahoo
from .providers.alpha_vantage import fetch_alpha_vantage
from .providers.google_scraper import fetch_google
from .strategies.breakout import breakout_strategy

async def get_market_data_tool(arguments: dict):
    symbol = arguments.get("symbol")
    interval = arguments.get("interval", "1d")
    lookback = int(arguments.get("lookback", 20))

    errors = []
    for fetcher in (fetch_yahoo, fetch_alpha_vantage, fetch_google):
        try:
            df = fetcher(symbol, interval, lookback)
            if df is not None and not df.empty:
                return df.tail(lookback).to_dict(orient="records")
        except Exception as e:
            errors.append(str(e))
    return {"error": "No data", "provider_errors": errors}


async def breakout_signal_tool(arguments: dict):
    symbol = arguments.get("symbol")
    interval = arguments.get("interval", "5m")
    lookback = int(arguments.get("lookback", 20))
    rr = int(arguments.get("rr", 3))

    errors = []
    for fetcher in (fetch_yahoo, fetch_alpha_vantage, fetch_google):
        try:
            df = fetcher(symbol, interval, lookback)
            if df is not None and not df.empty:
                result = breakout_strategy(df, rr=rr)
                return {"symbol": symbol, "strategy": "breakout", "result": result}
        except Exception as e:
            errors.append(str(e))

    return {"error": "No data", "provider_errors": errors}
