"""Portfolio models."""

from datetime import datetime
from sqlalchemy import Column, Integer, Float, DateTime, String
from app.database import Base


class Portfolio(Base):
    """Current portfolio state."""
    __tablename__ = "portfolio"

    id = Column(Integer, primary_key=True, autoincrement=True)
    total_capital = Column(Float, nullable=False, default=300000.0)
    invested_amount = Column(Float, nullable=False, default=0.0)
    available_cash = Column(Float, nullable=False, default=300000.0)
    total_pnl = Column(Float, nullable=False, default=0.0)
    total_pnl_pct = Column(Float, nullable=False, default=0.0)
    realized_pnl = Column(Float, nullable=False, default=0.0)
    unrealized_pnl = Column(Float, nullable=False, default=0.0)
    max_drawdown = Column(Float, nullable=False, default=0.0)
    win_count = Column(Integer, nullable=False, default=0)
    loss_count = Column(Integer, nullable=False, default=0)
    total_trades = Column(Integer, nullable=False, default=0)
    best_trade_pnl = Column(Float, nullable=False, default=0.0)
    worst_trade_pnl = Column(Float, nullable=False, default=0.0)
    current_heat = Column(Float, nullable=False, default=0.0)  # Total risk exposure %
    trading_mode = Column(String(10), nullable=False, default="paper")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class PortfolioSnapshot(Base):
    """Daily portfolio value snapshots for equity curve."""
    __tablename__ = "portfolio_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(DateTime, nullable=False, index=True)
    total_value = Column(Float, nullable=False)
    invested = Column(Float, nullable=False)
    cash = Column(Float, nullable=False)
    pnl = Column(Float, nullable=False)
    pnl_pct = Column(Float, nullable=False)
    open_positions = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
