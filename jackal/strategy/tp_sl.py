def dynamic_tp_sl(df, atr_window=14, tp_mult=1.8, sl_mult=1.0, side='long'):
    tr=(df['high']-df['low']).abs(); atr=tr.rolling(atr_window).mean()
    if side=='long': df['tp']=df['close']+tp_mult*atr; df['sl']=df['close']-sl_mult*atr
    else: df['tp']=df['close']-tp_mult*atr; df['sl']=df['close']+sl_mult*atr
    return df[['tp','sl']]
