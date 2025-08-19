import pandas as pd
from ..indicators.reversals import bullish_engulfing, bearish_engulfing

def entry_signals(df_15: pd.DataFrame, df_60: pd.DataFrame, rsi_buy=60, rsi_sell=40) -> pd.DataFrame:
    out=df_15.copy(); sma20_60=df_60['close'].rolling(20).mean(); up=df_60['close']>sma20_60; dn=df_60['close']<sma20_60
    out=out.join(up.rename('hour_up').reindex(out.index, method='ffill')); out=out.join(dn.rename('hour_dn').reindex(out.index, method='ffill'))
    out['bull_rev']=bullish_engulfing(out); out['bear_rev']=bearish_engulfing(out)
    out['sma9']=out['close'].rolling(9).mean(); out['sma20']=out['close'].rolling(20).mean(); out['sma50']=out['close'].rolling(50).mean()
    out['buy_cond']=(out['bull_rev']&(out['rsi']>=rsi_buy)&(out['sqz_break'])&(out['close']>out['sma9'])&(out['close']>out['sma20'])&(out['close']>out['sma50'])&(out['hour_up']==True))
    out['sell_cond']=(out['bear_rev']&(out['rsi']<=rsi_sell)&(out['sqz_break'])&(out['close']<out['sma9'])&(out['close']<out['sma20'])&(out['close']<out['sma50'])&(out['hour_dn']==True))
    return out[['buy_cond','sell_cond','sma20','sma50']]
