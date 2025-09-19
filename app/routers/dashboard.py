from fastapi import APIRouter, Query, Depends
from typing import Literal
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Holding
from ..services.compute import compute_dashboard

router = APIRouter()
BaseCCY = Literal["USD", "TWD"]

@router.get("/dashboard")
def get_dashboard(base_ccy: BaseCCY = Query("TWD"), window: str = Query("1M"),
                  db: Session = Depends(get_db)):
    holdings = db.query(Holding).all()
    # compute_dashboard 目前接受 Pydantic 的 HoldingOut，你可以讓它接受 ORM 或在內部轉型
    # 為了少改動，這裡簡單 inline 轉 dict 給 compute 使用：
    class H:
        def __init__(self, r: Holding):
            self.symbol = r.symbol
            self.market = r.market.value if hasattr(r.market, "value") else r.market
            self.qty = r.qty
            self.avg_cost = r.avg_cost
            self.ccy = r.ccy.value if hasattr(r.ccy, "value") else r.ccy
            self.type = r.type.value if getattr(r, "type", None) else None
    data = compute_dashboard([H(r) for r in holdings], base_ccy=base_ccy)
    data["window"] = window
    return data
