from sqlalchemy import Column, String, Float, Enum, DateTime, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.types import CHAR
from uuid import uuid4
import uuid
from .db import Base
import enum

class Market(str, enum.Enum):
    US = "US"
    TW = "TW"

class CCY(str, enum.Enum):
    USD = "USD"
    TWD = "TWD"

class HoldingType(str, enum.Enum):
    Active = "Active"
    Passive = "Passive"

def gen_uuid() -> str:
    return str(uuid.uuid4())

class Holding(Base):
    __tablename__ = "holdings"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), nullable=True)  # MVP: 先不做 auth，留欄位
    symbol = Column(String(64), nullable=False, index=True)
    market = Column(Enum(Market), nullable=False)
    qty = Column(Float, nullable=False, default=0)
    avg_cost = Column(Float, nullable=False, default=0)
    ccy = Column(Enum(CCY), nullable=False)
    type = Column(Enum(HoldingType), nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
