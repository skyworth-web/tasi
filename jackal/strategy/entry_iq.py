import pandas as pd

def entry_iq(df: pd.DataFrame)->pd.Series:
    index = df.index
    sqz_break = df['sqz_break'] if 'sqz_break' in df.columns else pd.Series(False, index=index)
    sma20 = df['sma20'] if 'sma20' in df.columns else pd.Series(0.0, index=index)
    sma50 = df['sma50'] if 'sma50' in df.columns else pd.Series(0.0, index=index)
    close = df['close'] if 'close' in df.columns else pd.Series(0.0, index=index)
    bull_rev = df['bull_rev'] if 'bull_rev' in df.columns else pd.Series(False, index=index)
    bear_rev = df['bear_rev'] if 'bear_rev' in df.columns else pd.Series(False, index=index)
    rsi = df['rsi'] if 'rsi' in df.columns else pd.Series(0.0, index=index)
    volume = df['volume'] if 'volume' in df.columns else pd.Series(0.0, index=index)

    score=(
        25*sqz_break.astype(int)
        +25*((sma20<close)&(sma20>sma50)).astype(int)
        +20*( (bull_rev|bear_rev).astype(int) )
        +15*rsi.between(60,70).astype(int)
        +15*(volume>volume.rolling(20).mean()).astype(int)
    )
    return score.clip(0,100)
