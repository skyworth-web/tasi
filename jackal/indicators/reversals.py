import pandas as pd

def bullish_engulfing(df: pd.DataFrame)->pd.Series:
    pr=df['close'].shift(1)<df['open'].shift(1); cg=df['close']>df['open']
    bp=(df['open'].shift(1)-df['close'].shift(1)).abs(); bc=(df['close']-df['open']).abs()
    return (cg&pr&(bc>bp)).fillna(False)

def bearish_engulfing(df: pd.DataFrame)->pd.Series:
    pg=df['close'].shift(1)>df['open'].shift(1); cr=df['close']<df['open']
    bp=(df['close'].shift(1)-df['open'].shift(1)).abs(); bc=(df['open']-df['close']).abs()
    return (cr&pg&(bc>bp)).fillna(False)
