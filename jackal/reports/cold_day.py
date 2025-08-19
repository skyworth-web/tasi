import os, time

def write_cold_day_note(out_dir: str):
    ts=time.strftime('%Y%m%d_%H%M%S'); path=os.path.join(out_dir,f'cold_day_{ts}.txt')
    with open(path,'w',encoding='utf-8') as f: f.write('No qualified signals today — cold day.')
    return path
