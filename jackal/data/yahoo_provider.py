from __future__ import annotations
import math
from typing import Optional
import pandas as pd

try:
    import yfinance as yf
except Exception:
    yf = None


def _to_yahoo_symbol(symbol: str, exchange: str) -> str:
    ex = (exchange or "").upper()
    if ex == "TADAWUL":
        return f"{symbol}.SR"
    # For common US exchanges, Yahoo uses the raw ticker
    return symbol


def _interval_to_period(interval: str, n_bars: int) -> str:
    key = interval.lower()
    if key.endswith("m"):
        minutes = int(key[:-1])
        total_minutes = max(1, minutes * max(1, n_bars))
        days = math.ceil(total_minutes / (60 * 6.5))  # approx trading hours per day
        # Yahoo caps 15m and under to ~60d, keep it reasonable
        return f"{min(max(days, 7), 60)}d"
    if key in ("60m", "1h"):
        days = math.ceil((60 * max(1, n_bars)) / (60 * 6.5))
        return f"{min(max(days, 30), 730)}d"  # up to 2y
    # Daily or above
    return "max"


def _normalize_interval(interval: str) -> str:
    key = interval.lower()
    if key in ("1m","2m","5m","15m","30m","60m"):
        return key
    if key in ("1h",):
        return "60m"
    return "1d"


def fetch_yahoo_ohlcv(symbol: str, exchange: str, interval: str = "15m", n_bars: int = 1000) -> pd.DataFrame:
    if yf is None:
        raise ImportError("yfinance is not installed. Please add 'yfinance' to requirements and pip install.")
    yf_symbol = _to_yahoo_symbol(symbol, exchange)
    yf_interval = _normalize_interval(interval)
    period = _interval_to_period(yf_interval, n_bars)

    ticker = yf.Ticker(yf_symbol)
    df = ticker.history(period=period, interval=yf_interval, auto_adjust=False, prepost=False)
    if df is None or df.empty:
        raise RuntimeError(f"No data returned from Yahoo for {exchange}:{symbol} ({yf_symbol}) @ {yf_interval}")

    df = df.reset_index().rename(columns={
        "Date": "timestamp",
        "Datetime": "timestamp",
        "Open": "open",
        "High": "high",
        "Low": "low",
        "Close": "close",
        "Volume": "volume",
    })
    # Standardize
    df["symbol"] = symbol
    cols = ["timestamp", "symbol", "open", "high", "low", "close", "volume"]
    df = df[cols]
    df["timestamp"] = pd.to_datetime(df["timestamp"]).dt.tz_localize(None)
    return df


