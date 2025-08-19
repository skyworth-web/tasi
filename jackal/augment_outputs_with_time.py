
from __future__ import annotations
import os, sys
import pandas as pd
from .utils.time_estimator import estimate_duration

def augment(csv_path: str, out_path: str | None = None):
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Input file not found: {csv_path}")
    df = pd.read_csv(csv_path)

    cols = {c.lower(): c for c in df.columns}
    entry_col = cols.get("entry") or cols.get("entry_price") or cols.get("price")
    tp_col    = cols.get("tp") or cols.get("target")
    vol_col   = cols.get("volume_ratio") or cols.get("vol_ratio")

    if not entry_col or not tp_col:
        df["expected_duration"] = "60–120 min"
        df["valid_until"] = ""
    else:
        durations, untils = [], []
        for _, row in df.iterrows():
            entry = float(row[entry_col])
            tp    = float(row[tp_col])
            vr    = float(row[vol_col]) if (vol_col and pd.notna(row[vol_col])) else None
            label, vu = estimate_duration(entry=entry, tp=tp, volume_ratio=vr)
            durations.append(label)
            untils.append(vu)
        df["expected_duration"] = durations
        df["valid_until"] = untils

    df["Duration"] = df["expected_duration"]

    if out_path is None:
        base, ext = os.path.splitext(csv_path)
        out_path = base + "_with_time" + ext
    df.to_csv(out_path, index=False)
    return out_path

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m jackal.augment_outputs_with_time <signals_csv> [out_csv]")
        sys.exit(1)
    inp = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    path = augment(inp, out)
    print(f"Augmented: {path}")
