from typing import List, Dict, Any
from datetime import datetime
from ..schemas import HoldingOut, KV, PnLBar, SummaryRow
from .quotes import get_quote
from .fx import convert

def compute_dashboard(holdings: List[HoldingOut], base_ccy: str = "TWD") -> Dict[str, Any]:
    """回傳 Dashboard 所需的所有欄位（簡化版）"""
    as_of = datetime.utcnow()
    rows: List[SummaryRow] = []
    total_value = 0.0
    total_cost  = 0.0

    # 逐筆計算
    for h in holdings:
        price, _ = get_quote(h.symbol, h.ccy)
        current_base = convert(price, h.ccy, base_ccy)
        cost_base = convert(h.avg_cost, h.ccy, base_ccy)

        market_value = current_base * h.qty
        cost_value   = cost_base * h.qty
        pnl_value    = market_value - cost_value
        profit_pct   = (pnl_value / cost_value) if cost_value > 0 else 0.0

        total_value += market_value
        total_cost  += cost_value

        rows.append(SummaryRow(
            symbol=h.symbol,
            qty=h.qty,
            avg_cost=cost_base,
            current=current_base,
            profit_pct=profit_pct,
            pnl=pnl_value,
            rsi=None,         # 之後接歷史價計算
            vol_pct=None,     # 之後接歷史價計算
            type=h.type
        ))

    total_pnl = total_value - total_cost
    ret_pct = (total_pnl / total_cost) if total_cost > 0 else 0.0

    # Allocation：依市值
    alloc = [KV(name=r.symbol, value=r.current * r.qty) for r in rows]
    alloc_sorted = sorted(alloc, key=lambda x: x.value, reverse=True)

    # Top10 市值
    top10 = alloc_sorted[:10]

    # PnL Bars（依損益排序）
    pnl_bars = [PnLBar(name=r.symbol, pnl=r.pnl) for r in rows]
    pnl_bars = sorted(pnl_bars, key=lambda x: x.pnl, reverse=True)

    # RSI / Vol / Monthly performers：先以空或假資料示意
    rsi_extremes: List[KV] = []      # 之後填入最高/最低 RSI
    volatility: List[KV] = []        # 之後填入最高波動度
    monthly_best: List[Dict[str, float]] = []
    monthly_worst: List[Dict[str, float]] = []

    return {
        "as_of": as_of,
        "base_ccy": base_ccy,
        "totals": {"value": total_value, "pnl": total_pnl, "ret_pct": ret_pct},
        "allocation_pie": {"data": [a.model_dump() for a in alloc_sorted]},
        "pnl_bars": [b.model_dump() for b in pnl_bars],
        "top10_market_value": [t.model_dump() for t in top10],
        "rsi_extremes": [kv.model_dump() for kv in rsi_extremes],
        "volatility": [kv.model_dump() for kv in volatility],
        "monthly_performers": {
            "best": monthly_best, "worst": monthly_worst
        },
        "summary_table": {"rows": [r.model_dump() for r in rows]},
    }
