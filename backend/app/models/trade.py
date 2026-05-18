"""Trade signal and position models."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database import Base


class TradeSignal(Base):
    """AI-generated trade signal with full trade plan."""
    __tablename__ = "trade_signals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True)
    asset_type = Column(String(20), nullable=False)  # Stock, ETF, Futures, Options
    direction = Column(String(10), nullable=False)  # BUY, SELL
    sector = Column(String(50), nullable=True)

    # Price levels
    entry_price = Column(Float, nullable=False)
    stop_loss = Column(Float, nullable=False)
    target_1 = Column(Float, nullable=False)
    target_2 = Column(Float, nullable=True)
    current_price = Column(Float, nullable=True)

    # Trade metrics
    risk_reward = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    capital_allocation_pct = Column(Float, nullable=False)
    expected_holding_days = Column(Integer, nullable=False)
    confidence = Column(Float, nullable=False)  # 0-100

    # AI scoring breakdown
    ai_score = Column(Float, nullable=False)  # 0-100 composite
    technical_score = Column(Float, nullable=True)
    momentum_score = Column(Float, nullable=True)
    volume_score = Column(Float, nullable=True)
    trend_score = Column(Float, nullable=True)
    relative_strength_score = Column(Float, nullable=True)

    # Trade plan
    thesis = Column(Text, nullable=False)
    risk_level = Column(String(20), nullable=False)  # Low, Medium, High
    exit_conditions = Column(Text, nullable=True)

    # Status
    status = Column(String(20), nullable=False, default="active")  # active, executed, expired, cancelled
    is_paper = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)

    # Relationships
    positions = relationship("Position", back_populates="signal")


class Position(Base):
    """An executed trade position (paper or live)."""
    __tablename__ = "positions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    signal_id = Column(Integer, ForeignKey("trade_signals.id"), nullable=True)
    symbol = Column(String(20), nullable=False, index=True)
    asset_type = Column(String(20), nullable=False)
    sector = Column(String(50), nullable=True)
    direction = Column(String(10), nullable=False)

    # Prices
    entry_price = Column(Float, nullable=False)
    current_price = Column(Float, nullable=True)
    exit_price = Column(Float, nullable=True)
    stop_loss = Column(Float, nullable=False)
    trailing_stop = Column(Float, nullable=True)
    target_1 = Column(Float, nullable=False)
    target_2 = Column(Float, nullable=True)

    # Position sizing
    quantity = Column(Integer, nullable=False)
    invested_amount = Column(Float, nullable=False)

    # P&L
    pnl = Column(Float, default=0.0)
    pnl_pct = Column(Float, default=0.0)
    max_pnl = Column(Float, default=0.0)
    max_drawdown = Column(Float, default=0.0)

    # Status
    status = Column(String(20), nullable=False, default="open")  # open, closed, stopped_out
    exit_reason = Column(String(50), nullable=True)  # target_hit, stop_loss, trailing_stop, manual
    is_paper = Column(Boolean, default=True)

    # Timestamps
    opened_at = Column(DateTime, default=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    signal = relationship("TradeSignal", back_populates="positions")
