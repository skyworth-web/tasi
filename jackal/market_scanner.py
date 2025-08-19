from __future__ import annotations
import os, time
import pandas as pd
from typing import List, Dict

from .config import load_config
from .indicators.squeeze_pro import squeeze_pro
from .indicators.sma import sma
from .indicators.rsi import rsi
from .strategy.entry_rules import entry_signals
from .strategy.entry_iq import entry_iq
from .strategy.tp_sl import dynamic_tp_sl
from .filters.volume_active import volume_is_active
from .filters.active_day import is_active_day
from .filters.institutional import institutional_flow
from .filters.heavy_exclusion import exclude_heavy
from .filters.rm_roi import rm_roi_accept

try:
    from .data.tradingview_provider import fetch_tradingview_ohlcv
except Exception:
    fetch_tradingview_ohlcv = None
try:
    from .data.yahoo_provider import fetch_yahoo_ohlcv
except Exception:
    fetch_yahoo_ohlcv = None


def _resample(df: pd.DataFrame, timeframe: str) -> pd.DataFrame:
    df = df.copy().set_index('timestamp')
    rule = {'5m':'5min', '15m':'15min', '60m':'60min'}[timeframe]
    o=df['open'].resample(rule).first(); h=df['high'].resample(rule).max(); l=df['low'].resample(rule).min(); c=df['close'].resample(rule).last(); v=df['volume'].resample(rule).sum(); s=df['symbol'].resample(rule).last()
    out=pd.concat([s.rename('symbol'), o,h,l,c,v],axis=1).dropna().reset_index()
    return out


def _fetch(symbol: str, exchange: str, provider: str, interval: str, bars: int) -> pd.DataFrame:
    if provider == 'tv':
        if fetch_tradingview_ohlcv is None:
            raise RuntimeError('provider tv requires tvDatafeed installed')
        return fetch_tradingview_ohlcv(symbol=symbol, exchange=exchange, interval=interval, n_bars=bars)
    else:
        if fetch_yahoo_ohlcv is None:
            raise RuntimeError('provider yahoo requires yfinance installed')
        return fetch_yahoo_ohlcv(symbol=symbol, exchange=exchange, interval=interval, n_bars=bars)


def analyze_symbol(symbol: str, exchange: str, provider: str = 'tv') -> Dict:
    cfg = load_config()
    # fetch base at highest resolution 5m to derive 15m & 60m
    df5 = _fetch(symbol, exchange, provider, '5m', 3000)
    df15 = _resample(df5, '15m')
    df60 = _resample(df5, '60m')

    # indicators on 15m
    df = df15.copy()
    df = squeeze_pro(df)
    df['rsi']=rsi(df['close']).clip(0,100)
    df['sma20']=sma(df['close'],20); df['sma50']=sma(df['close'],50)
    df['active_vol']=volume_is_active(df); df['active_day']=is_active_day(df); df['inst_flow']=institutional_flow(df)

    signals = entry_signals(df.set_index('timestamp'), df60.set_index('timestamp'), cfg.rsi_buy_threshold, cfg.rsi_sell_threshold)
    signals = signals.drop(columns=['sma20','sma50'], errors='ignore')
    df = df.set_index('timestamp').join(signals).reset_index()

    dftpsl = dynamic_tp_sl(df.copy()); df['tp']=dftpsl['tp']; df['sl']=dftpsl['sl']
    df['entry_iq']=entry_iq(df)

    # filters
    exclude_rows=[]; candidates=[]
    if exclude_heavy(symbol, cfg.heavy_symbols):
        exclude_rows.append({'symbol':symbol,'reason':'heavy_symbol_excluded'})
    else:
        for _, row in df.iterrows():
            if not (row.get('buy_cond',False) and row['active_vol'] and row['active_day'] and row['inst_flow']):
                continue
            if not rm_roi_accept(row, capital=10000.0, max_locked_cap_ratio=cfg.max_locked_cap_ratio, min_expected_rr=cfg.min_rr):
                exclude_rows.append({'symbol':symbol,'reason':'capital_or_rr_reject'}); continue
            if row['entry_iq'] < cfg.entry_iq_min:
                exclude_rows.append({'symbol':symbol,'reason':'entry_iq_below_min'}); continue
            candidates.append(row)

    result = {
        'symbol': symbol,
        'candidates': candidates,
        'excluded': exclude_rows,
        'last_bar_ts': df['timestamp'].max() if not df.empty else None,
    }
    return result


def scan_market(symbols: List[str], exchange: str = 'TADAWUL', provider: str = 'tv') -> pd.DataFrame:
    rows = []
    for sym in symbols:
        try:
            res = analyze_symbol(sym, exchange, provider)
            for row in res['candidates']:
                # compute simple RR
                risk = abs(row['close'] - row['sl'])
                reward = abs(row['tp'] - row['close'])
                rr = (reward / risk) if risk > 0 else 0.0
                rows.append({
                    'symbol': sym,
                    'timestamp': row['timestamp'],
                    'close': row['close'],
                    'tp': row['tp'],
                    'sl': row['sl'],
                    'entry_iq': row['entry_iq'],
                    'rr': rr
                })
        except Exception as e:
            rows.append({'symbol': sym, 'error': str(e)})
    return pd.DataFrame(rows)


