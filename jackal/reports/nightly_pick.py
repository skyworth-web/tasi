import pandas as pd, os, time

def write_nightly_pick(row: dict, out_dir: str):
    ts=time.strftime('%Y%m%d_%H%M%S'); path=os.path.join(out_dir,f'nightly_{ts}.csv'); pd.DataFrame([row]).to_csv(path,index=False,encoding='utf-8-sig'); return path
