import pandas as pd, os, time

def write_exclusion_report(rows: list[dict], out_dir: str):
    if not rows: return None
    df=pd.DataFrame(rows); ts=time.strftime('%Y%m%d_%H%M%S'); path=os.path.join(out_dir,f'exclusion_{ts}.csv'); df.to_csv(path,index=False,encoding='utf-8-sig'); return path
