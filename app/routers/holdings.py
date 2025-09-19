from __future__ import annotations

from datetime import datetime
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Holding
from ..schemas import HoldingIn, HoldingOut

router = APIRouter()


# ---------- Helpers ----------

def _to_out(h: Holding) -> HoldingOut:
    """ORM -> Pydantic out model"""
    return HoldingOut(
        id=h.id,
        symbol=h.symbol,
        market=(h.market.value if hasattr(h.market, "value") else h.market),
        qty=h.qty,
        avg_cost=h.avg_cost,
        ccy=(h.ccy.value if hasattr(h.ccy, "value") else h.ccy),
        type=(h.type.value if getattr(h, "type", None) else None),
        updated_at=h.updated_at or datetime.utcnow(),
    )


def _upsert_one(db: Session, payload: HoldingIn) -> Holding:
    """
    Upsert by (symbol, ccy).
    若未來有 user_id，記得把條件改成 (user_id, symbol, ccy) 並加唯一索引。
    """
    row: Holding | None = (
        db.query(Holding)
        .filter(Holding.symbol == payload.symbol, Holding.ccy == payload.ccy)
        .first()
    )
    if row:
        row.market = payload.market
        row.qty = payload.qty
        row.avg_cost = payload.avg_cost
        row.type = payload.type
    else:
        row = Holding(
            symbol=payload.symbol,
            market=payload.market,
            qty=payload.qty,
            avg_cost=payload.avg_cost,
            ccy=payload.ccy,
            type=payload.type,
        )
        db.add(row)
    return row


# ---------- Schemas (local, for bulk) ----------

class BulkHoldingsIn(BaseModel):
    items: List[HoldingIn]


# ---------- Routes ----------

@router.get("/holdings", response_model=Dict[str, List[HoldingOut]])
def list_holdings(db: Session = Depends(get_db)):
    rows = db.query(Holding).all()
    return {"items": [_to_out(r) for r in rows]}


@router.post("/holdings", response_model=Dict[str, str], status_code=201)
def create_or_update_holding(h: HoldingIn, db: Session = Depends(get_db)):
    row = _upsert_one(db, h)
    db.commit()
    db.refresh(row)
    return {"id": row.id}


@router.patch("/holdings/{hid}", response_model=HoldingOut)
def update_holding(hid: str, patch: HoldingIn, db: Session = Depends(get_db)):
    row: Holding | None = db.get(Holding, hid)
    if not row:
        raise HTTPException(status_code=404, detail="holding not found")

    row.symbol = patch.symbol
    row.market = patch.market
    row.qty = patch.qty
    row.avg_cost = patch.avg_cost
    row.ccy = patch.ccy
    row.type = patch.type

    db.commit()
    db.refresh(row)
    return _to_out(row)


@router.delete("/holdings/{hid}", response_model=Dict[str, bool])
def delete_holding(hid: str, db: Session = Depends(get_db)):
    row: Holding | None = db.get(Holding, hid)
    if not row:
        raise HTTPException(status_code=404, detail="holding not found")
    db.delete(row)
    db.commit()
    return {"ok": True}


@router.post("/holdings/bulk", response_model=Dict[str, int])
def upsert_holdings_bulk(payload: BulkHoldingsIn, db: Session = Depends(get_db)):
    """
    批次 upsert（以 symbol+ccy 當唯一鍵）。
    回傳更新/新增的筆數。
    """
    count = 0
    for item in payload.items:
        _upsert_one(db, item)
        count += 1
    db.commit()
    return {"updated": count}
