import pandas as pd
def institutional_flow(df: pd.DataFrame,vol_mult:float=1.5)->pd.Series:
    body=(df['close']-df['open']).abs(); body_avg=body.rolling(20).mean(); vol_spike=df['volume']>vol_mult*df['volume'].rolling(20).mean(); return (vol_spike&(body>body_avg)).fillna(False)
