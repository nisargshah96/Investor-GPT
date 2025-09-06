# market_data_mcp/app/routes.py

from fastapi import APIRouter, Depends, Query, HTTPException
from .auth import verify_api_key
from .tools import get_market_data_tool, breakout_signal_tool
from .providers.yahoo_finance import fetch_yahoo
from .providers.alpha_vantage import fetch_alpha_vantage
from .providers.google_scraper import fetch_google
from .strategies.breakout import breakout_strategy
from .utils.discord_notifier import send_discord_alert

router = APIRouter()

TOOLS_SPEC = {
    "tools": [
        {"name": "get_market_data"},
        {"name": "breakout_signal"}
    ]
}


@router.get("/.well-known/mcp.json")
async def well_known():
    """Expose available tools for MCP discovery."""
    return TOOLS_SPEC


@router.get("/tools/list")
async def tools_list():
    """List tools in plain JSON."""
    return TOOLS_SPEC


# Utility for REST + tools_call
def load_candles(symbol: str, interval: str, lookback: int):
    """Try Yahoo → AlphaVantage → Google; return (df, errors)."""
    errors = []
    for fetcher in (fetch_yahoo, fetch_alpha_vantage, fetch_google):
        try:
            df = fetcher(symbol, interval, lookback)
            if df is not None and not df.empty:
                return df, errors
        except Exception as e:
            errors.append(str(e))
    return None, errors


# Direct REST API
@router.get("/market-data/{symbol}")
async def get_market_data(
    symbol: str,
    interval: str = "1d",
    lookback: int = 20,
    _: str = Depends(verify_api_key),
):
    """Fetch OHLC market data directly."""
    return await get_market_data_tool({
        "symbol": symbol,
        "interval": interval,
        "lookback": lookback
    })


@router.get("/breakout/{symbol}")
async def breakout(
    symbol: str,
    interval: str = Query("5m", description="Candle interval (e.g. 1m, 5m, 15m)"),
    lookback: int = Query(20, description="Number of candles to look back"),
    rr: int = Query(3, description="Risk-reward multiple"),
    notify_when_no_signal: bool = Query(False, description="Send neutral alert if no signal"),
    _: str = Depends(verify_api_key),
):
    """Breakout strategy endpoint with optional Discord notification."""
    df, errors = load_candles(symbol, interval, lookback)
    if df is None:
        return {
            "symbol": symbol,
            "strategy": "breakout",
            "error": "No data from providers",
            "provider_errors": errors,
        }

    result = breakout_strategy(df, rr=rr)
    payload = {"symbol": symbol, "strategy": "breakout", "result": result}

    try:
        send_discord_alert(payload, notify_when_no_signal)
    except Exception as e:
        print(f"[WARN] Discord notify failed: {e}")

    return payload


@router.post("/tools/call")
async def tools_call(
    request: dict,
    _: str = Depends(verify_api_key),
):
    """
    MCP-style tool dispatcher.

    Example body:
    {
      "name": "breakout_signal",
      "arguments": {
        "symbol": "RELIANCE",
        "interval": "5m",
        "lookback": 20,
        "rr": 3,
        "notify_when_no_signal": true
      }
    }
    """
    tool_name = request.get("name")
    args = request.get("arguments", {})

    if tool_name == "get_market_data":
        return await get_market_data_tool(args)

    if tool_name == "breakout_signal":
        symbol = args.get("symbol")
        if not symbol:
            raise HTTPException(status_code=400, detail="symbol is required")

        interval = args.get("interval", "5m")
        lookback = int(args.get("lookback", 20))
        rr = int(args.get("rr", 3))
        notify_when_no_signal = bool(args.get("notify_when_no_signal", False))

        df, errors = load_candles(symbol, interval, lookback)
        if df is None:
            return {
                "symbol": symbol,
                "strategy": "breakout",
                "error": "No data from providers",
                "provider_errors": errors,
            }

        result = breakout_strategy(df, rr=rr)
        payload = {"symbol": symbol, "strategy": "breakout", "result": result}

        try:
            send_discord_alert(payload, notify_when_no_signal)
        except Exception as e:
            print(f"[WARN] Discord notify failed: {e}")

        return payload

    raise HTTPException(status_code=404, detail=f"Tool '{tool_name}' not found")
