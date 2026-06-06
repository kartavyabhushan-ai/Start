from sqlalchemy import Column, String, DateTime, Integer, Float, BigInteger, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from src.db.session import Base
from sqlalchemy.sql import func
import uuid

class BrokerSession(Base):
    __tablename__ = "broker_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    broker_name = Column(String, nullable=False)
    access_token = Column(String, nullable=True)
    refresh_token = Column(String, nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(String, nullable=False, default="DISCONNECTED")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class Instrument(Base):
    __tablename__ = "instruments"

    instrument_key = Column(String, primary_key=True)
    symbol = Column(String, index=True, nullable=False)
    name = Column(String)
    exchange = Column(String)
    instrument_type = Column(String)
    lot_size = Column(Integer)
    tick_size = Column(Float)
    last_update = Column(DateTime(timezone=True))

class UniverseConfig(Base):
    __tablename__ = "universe_config"

    id = Column(Integer, primary_key=True, autoincrement=True)
    mode = Column(String, nullable=False, default="DYNAMIC_TOP100")
    active_symbols = Column(JSONB, nullable=False, default=[])
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

# TimescaleDB hypertable models (schema representation, actual hypertable creation in SQL)
class MarketTick(Base):
    __tablename__ = "market_ticks"

    time = Column(DateTime(timezone=True), primary_key=True, nullable=False)
    instrument_key = Column(String, primary_key=True, nullable=False)
    ltp = Column(Float)
    volume = Column(Integer)
    bid_1 = Column(Float)
    ask_1 = Column(Float)
    bid_qty_1 = Column(Integer)
    ask_qty_1 = Column(Integer)
    # We will expand bid/ask depth up to 5 levels as required by Upstox Market Depth

class HistoricalEOD(Base):
    __tablename__ = "historical_eod"

    date = Column(DateTime(timezone=True), primary_key=True, nullable=False)
    instrument_key = Column(String, primary_key=True, nullable=False)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(BigInteger)
    atr_20 = Column(Float)
    avg_vol_20 = Column(BigInteger)
