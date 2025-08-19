from __future__ import annotations
import os
import pandas as pd
from typing import List


def load_symbols_from_csv(path: str) -> List[str]:
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Symbols file not found: {path}")
    df = pd.read_csv(path)
    cols = {c.lower(): c for c in df.columns}
    if "symbol" in cols:
        return [str(s).strip() for s in df[cols["symbol"]].dropna().unique().tolist()]
    # fallback: first column
    first = df.columns[0]
    return [str(s).strip() for s in df[first].dropna().unique().tolist()]


def load_tasi_symbols(symbols_file: str | None = None) -> List[str]:
    path = symbols_file or os.getenv("TASI_SYMBOLS_CSV")
    if not path:
        raise RuntimeError("Please provide a TASI symbols CSV via --symbols-file or TASI_SYMBOLS_CSV env var.")
    return load_symbols_from_csv(path)


