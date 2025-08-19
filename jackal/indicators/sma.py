import pandas as pd
def sma(s: pd.Series, w:int)->pd.Series: return s.rolling(w).mean()
