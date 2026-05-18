"""Market regime and backtest result models."""

from datetime import datetime
from sqlalchemy import Column, Integer, Float, DateTime, String, Text
from app.database import Base


class MarketRegime(Base):
    """Detected market regime snapshots."""
    __tablename__ = "market_regimes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    regime = Column(String(20), nullable=False)  # bullish, bearish, sideways, volatile
    nifty_trend = Column(String(10), nullable=True)  # up, down, flat
    nifty_price = Column(Float, nullable=True)
    nifty_change_pct = Column(Float, nullable=True)
    india_vix = Column(Float, nullable=True)
    advance_decline_ratio = Column(Float, nullable=True)
    fii_net = Column(Float, nullable=True)  # FII net buy/sell in crores
    dii_net = Column(Float, nullable=True)  # DII net buy/sell in crores
    breadth_pct = Column(Float, nullable=True)  # % stocks above 200 DMA
    sector_leaders = Column(Text, nullable=True)  # JSON list of strong sectors
    sector_laggards = Column(Text, nullable=True)  # JSON list of weak sectors
    detected_at = Column(DateTime, default=datetime.utcnow)


class BacktestResult(Base):
    """Results from strategy backtests."""
    __tablename__ = "backtest_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    strategy_name = Column(String(100), nullable=False)
    params_json = Column(Text, nullable=True)
    symbol = Column(String(20), nullable=True)  # null = portfolio-level
    start_date = Column(String(20), nullable=True)
    end_date = Column(String(20), nullable=True)

    # Performance metrics
    total_return = Column(Float, nullable=False)
    total_return_pct = Column(Float, nullable=False)
    cagr = Column(Float, nullable=True)
    sharpe_ratio = Column(Float, nullable=True)
    sortino_ratio = Column(Float, nullable=True)
    max_drawdown = Column(Float, nullable=False)
    max_drawdown_pct = Column(Float, nullable=False)
    win_rate = Column(Float, nullable=False)
    profit_factor = Column(Float, nullable=True)
    total_trades = Column(Integer, nullable=False)
    avg_holding_days = Column(Float, nullable=True)

    # Equity curve data (JSON array)
    equity_curve_json = Column(Text, nullable=True)
    trades_json = Column(Text, nullable=True)

    run_at = Column(DateTime, default=datetime.utcnow)
