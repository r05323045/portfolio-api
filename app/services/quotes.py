from typing import Dict, Tuple
from datetime import datetime, timedelta

# 簡單 stub：你之後可替換成呼叫外部 API + 快取
_QUOTES: Dict[Tuple[str, str], Tuple[float, datetime]] = {
    ("VOO", "USD"): (604.44, datetime.utcnow()),
    ("QQQ", "USD"): (496.12, datetime.utcnow()),
    ("PLTR", "USD"): (48.20, datetime.utcnow()),
    ("TSLA", "USD"): (263.11, datetime.utcnow()),
    ("2330.TW", "TWD"): (990.0, datetime.utcnow()),
}

def get_quote(symbol: str, ccy: str) -> Tuple[float, datetime]:
    key = (symbol, ccy)
    if key in _QUOTES:
        return _QUOTES[key]
    # default fallback
    return (100.0, datetime.utcnow() - timedelta(days=1))

def upsert_quote(symbol: str, ccy: str, price: float):
    _QUOTES[(symbol, ccy)] = (price, datetime.utcnow())
