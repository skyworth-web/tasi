def rm_roi_accept(row, capital: float, max_locked_cap_ratio: float = 0.10, min_expected_rr: float = 1.5) -> bool:
    price=float(row.get('entry', row.get('close',0.0))); tp=float(row.get('tp',0.0)); sl=float(row.get('sl',0.0))
    if price<=0 or capital<=0: return False
    if (price/capital) > max_locked_cap_ratio: return False
    risk=abs(price-sl); reward=abs(tp-price)
    if risk<=0: return False
    return (reward/risk) >= min_expected_rr
