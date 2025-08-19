import pandas as pd, numpy as np

def rsi(series: pd.Series, period:int=14)->pd.Series:
    d=series.diff(); up=(d.clip(lower=0)).ewm(alpha=1/period,adjust=False).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/period,adjust=False).mean(); rs=up/(dn.replace(0,1e-10)); return 100-(100/(1+rs))
