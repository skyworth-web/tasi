import pandas as pd

def bollinger_bands(c: pd.Series,w=20,std=2.0):
    ma=c.rolling(w).mean(); sd=c.rolling(w).std(ddof=0); return ma+std*sd, ma, ma-std*sd

def keltner_channels(h,l,c,ema_w=20,atr_w=20,m=1.5):
    ema=c.ewm(span=ema_w,adjust=False).mean(); tr=(h-l).abs(); atr=tr.rolling(atr_w).mean(); return ema+m*atr, ema, ema-m*atr

def squeeze_pro(df: pd.DataFrame)->pd.DataFrame:
    bu,_,bl=bollinger_bands(df['close']); ku,_,kl=keltner_channels(df['high'],df['low'],df['close'])
    out=df.copy(); out['sqz_in']=((bu<ku)&(bl>kl)).fillna(False); out['sqz_break']=((bu>=ku)|(bl<=kl)).fillna(False); return out
