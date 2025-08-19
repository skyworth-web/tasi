
from __future__ import annotations
import math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

RIYADH_TZ = ZoneInfo("Asia/Riyadh")

def _bucket_minutes(tp_pct: float, volume_ratio: float) -> tuple[int, int]:
    vr = max(0.5, min(volume_ratio or 1.0, 3.0))
    if tp_pct <= 0.015:
        base = (30, 60)
    elif tp_pct <= 0.03:
        base = (60, 150)
    else:
        base = (120, 240)
    speed = 1.0 / vr
    lo = int(base[0] * speed)
    hi = int(base[1] * speed)
    lo = max(15, lo)
    hi = min(hi, 240)
    return lo, hi

def estimate_duration(entry: float, tp: float, volume_ratio: float | None = None):
    if not entry or not tp or entry <= 0:
        return "N/A", None
    tp_pct = abs((tp - entry) / entry)
    lo, hi = _bucket_minutes(tp_pct, (volume_ratio or 1.0))
    label = f"{lo}\u2013{hi} min (target≈{tp_pct*100:.1f}%)"
    from datetime import datetime, timedelta
    valid_until = (datetime.now(ZoneInfo("Asia/Riyadh")) + timedelta(minutes=hi)).strftime("%Y-%m-%d %H:%M %Z")
    return label, valid_until
