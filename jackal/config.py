from pydantic import BaseModel
from datetime import time
class JackalConfig(BaseModel):
    timezone: str = "Asia/Riyadh"
    session_start: time = time(10,0)
    session_end: time = time(15,0)
    rsi_buy_threshold: int = 60
    rsi_sell_threshold: int = 40
    entry_iq_min: int = 85
    volume_ma_window: int = 20
    min_rr: float = 1.8
    max_locked_cap_ratio: float = 0.08
    heavy_symbols: list[str] = ["2222","2010","7010","1180"]
def load_config() -> "JackalConfig":
    return JackalConfig()
