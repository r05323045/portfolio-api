from datetime import datetime
from typing import Tuple

# 1 USD = 32.5 TWD（示意）
_FX_USD_TWD: Tuple[float, datetime] = (32.5, datetime.utcnow())

def get_fx_pair(pair: str) -> Tuple[float, datetime]:
    if pair == "USD/TWD":
        return _FX_USD_TWD
    # 回傳 1.0 當相同幣別或未知
    return (1.0, datetime.utcnow())

def convert(amount: float, from_ccy: str, to_ccy: str) -> float:
    if from_ccy == to_ccy:
        return amount
    if from_ccy == "USD" and to_ccy == "TWD":
        rate, _ = get_fx_pair("USD/TWD")
        return amount * rate
    if from_ccy == "TWD" and to_ccy == "USD":
        rate, _ = get_fx_pair("USD/TWD")
        return amount / rate
    # 其他幣別之後擴充
    return amount
