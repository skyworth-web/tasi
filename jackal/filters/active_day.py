import pandas as pd
def is_active_day(df: pd.DataFrame,w:int=20,m:float=1.0)->pd.Series:
    tr=(df['high']-df['low']).abs(); return (tr>m*tr.rolling(w).mean()).fillna(False)
