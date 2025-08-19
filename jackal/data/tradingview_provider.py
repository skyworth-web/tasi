import os, time
from typing import Optional
import pandas as pd

try:
    from tvDatafeed import TvDatafeed, Interval
except Exception as _:
    TvDatafeed = None
    Interval = None


_INTERVAL_MAP = {
    "1m": "in_1_minute",
    "3m": "in_3_minute",
    "5m": "in_5_minute",
    "15m": "in_15_minute",
    "30m": "in_30_minute",
    "45m": "in_45_minute",
    "60m": "in_1_hour",
    "1h": "in_1_hour",
    "2h": "in_2_hour",
    "4h": "in_4_hour",
    "D": "in_daily",
    "1D": "in_daily",
    "W": "in_weekly",
    "M": "in_monthly",
}


def _resolve_interval(interval_str: str):
    if Interval is None:
        raise ImportError("tvDatafeed is not installed. Please add 'tvdatafeed' to requirements and pip install.")
    key = interval_str.strip()
    if key not in _INTERVAL_MAP:
        raise ValueError(f"Unsupported interval: {interval_str}. Supported: {sorted(_INTERVAL_MAP.keys())}")
    attr = _INTERVAL_MAP[key]
    return getattr(Interval, attr)


def fetch_tradingview_ohlcv(
    symbol: str,
    exchange: str,
    interval: str = "15m",
    n_bars: int = 1000,
    username: Optional[str] = None,
    password: Optional[str] = None,
) -> pd.DataFrame:
    """
    Fetch OHLCV historical bars from TradingView using tvDatafeed.

    Returns a DataFrame with columns: timestamp, symbol, open, high, low, close, volume
    """
    if TvDatafeed is None:
        raise ImportError("tvDatafeed is not installed. Please add 'tvdatafeed' to requirements and pip install.")

    interval_enum = _resolve_interval(interval)

    # Allow env-based credentials to be used if not explicitly provided
    if username is None:
        username = os.getenv("TV_USERNAME")
    if password is None:
        password = os.getenv("TV_PASSWORD")

    # Optional proxy support via env
    proxies = None
    http_proxy = os.getenv("TV_HTTP_PROXY") or os.getenv("HTTP_PROXY")
    https_proxy = os.getenv("TV_HTTPS_PROXY") or os.getenv("HTTPS_PROXY")
    if http_proxy or https_proxy:
        proxies = {}
        if http_proxy: proxies["http"] = http_proxy
        if https_proxy: proxies["https"] = https_proxy

    tv = TvDatafeed(username=username, password=password, proxies=proxies) if proxies is not None else TvDatafeed(username=username, password=password)

    # Simple retry to handle transient disconnects
    last_err = None
    for _ in range(3):
        try:
            df = tv.get_hist(symbol=symbol, exchange=exchange, interval=interval_enum, n_bars=n_bars)
            break
        except Exception as e:
            last_err = e
            time.sleep(1.0)
            df = None
    if df is None or df.empty:
        raise RuntimeError(f"No data returned from TradingView for {exchange}:{symbol} @ {interval} | err={last_err}")

    df = df.reset_index()
    # Normalize case of column names
    df.columns = [str(c).lower() for c in df.columns]
    # Harmonize time column name
    if "timestamp" not in df.columns:
        if "datetime" in df.columns:
            df = df.rename(columns={"datetime": "timestamp"})
        elif "time" in df.columns:
            df = df.rename(columns={"time": "timestamp"})
        elif "date" in df.columns:
            df = df.rename(columns={"date": "timestamp"})
        else:
            raise ValueError("Could not find a timestamp column in TradingView data")

    df["symbol"] = symbol
    # Standardize column order
    cols = ["timestamp", "symbol", "open", "high", "low", "close", "volume"]
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"tvDatafeed missing expected columns: {missing}")
    df = df[cols]
    # Ensure timestamp is timezone-naive pandas datetime64[ns]
    df["timestamp"] = pd.to_datetime(df["timestamp"]).dt.tz_localize(None)
    return df