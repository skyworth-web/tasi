
from __future__ import annotations
import os, glob, pandas as pd

def find_latest_csv(outputs_dir: str = "outputs"):
    if not os.path.isdir(outputs_dir):
        return None
    files = glob.glob(os.path.join(outputs_dir, "*.csv"))
    if not files:
        return None
    files.sort(key=os.path.getmtime, reverse=True)
    return files[0]

def build_message_from_csv(csv_path: str) -> str:
    df = pd.read_csv(csv_path)
    # Try to map common columns
    cols = {c.lower(): c for c in df.columns}
    symbol = cols.get("symbol") or cols.get("ticker") or list(df.columns)[0]
    signal = cols.get("signal")
    entry  = cols.get("entry") or cols.get("entry_price") or cols.get("price")
    tp     = cols.get("tp") or cols.get("target")
    sl     = cols.get("sl") or cols.get("stop") or cols.get("stop_loss")
    iq     = cols.get("entry_iq") or cols.get("iq")  # optional
    roi    = cols.get("rm_roi") or cols.get("roi")   # optional
    dur    = cols.get("expected_duration") or cols.get("duration")

    row = df.iloc[0]

    parts = []
    parts.append(f"Jackal Signal")
    if symbol: parts.append(f"Symbol: {row[symbol]}")
    if signal: parts.append(f"Signal: {row[signal]}")
    if entry:  parts.append(f"Entry: {row[entry]}")
    if tp:     parts.append(f"TP: {row[tp]}")
    if sl:     parts.append(f"SL: {row[sl]}")
    if iq and not pd.isna(row[iq]):  parts.append(f"IQ: {row[iq]}")
    if roi and not pd.isna(row[roi]): parts.append(f"ROI: {row[roi]}")
    if dur and not pd.isna(row[dur]): parts.append(f"Trade Duration: {row[dur]}")
    else: parts.append("Trade Duration: 60–120 min")
    return " | ".join(parts)
