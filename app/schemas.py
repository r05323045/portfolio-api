from typing import List, Optional, Literal, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID, uuid4

# ---- Holdings ----

HoldingType = Literal["Active", "Passive"]
Market = Literal["US", "TW"]
CCY = Literal["USD", "TWD"]

class HoldingIn(BaseModel):
    symbol: str
    market: Market
    qty: float = Field(ge=0)
    avg_cost: float = Field(ge=0)
    ccy: CCY
    type: Optional[HoldingType] = "Active"

class HoldingOut(HoldingIn):
    id: UUID
    updated_at: datetime

# ---- Dashboard ----

class KV(BaseModel):
    name: str
    value: float

class NameValuePct(BaseModel):
    name: str
    ret_pct: float

class PnLBar(BaseModel):
    name: str
    pnl: float

class SummaryRow(BaseModel):
    symbol: str
    qty: float
    avg_cost: float
    current: float
    profit_pct: float
    pnl: float
    rsi: Optional[float] = None
    vol_pct: Optional[float] = None
    type: Optional[HoldingType] = None

class DashboardResponse(BaseModel):
    as_of: datetime
    base_ccy: CCY
    totals: Dict[str, float]
    allocation_pie: Dict[str, Any]
    pnl_bars: List[PnLBar]
    top10_market_value: List[KV]
    rsi_extremes: List[KV]
    volatility: List[KV]
    monthly_performers: Dict[str, List[NameValuePct]]
    summary_table: Dict[str, List[SummaryRow]]
