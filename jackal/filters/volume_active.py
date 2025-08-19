import pandas as pd
def volume_is_active(df: pd.DataFrame,w:int=20)->pd.Series: return (df['volume']>df['volume'].rolling(w).mean()).fillna(False)
