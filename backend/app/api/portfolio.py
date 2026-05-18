"""Portfolio API endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.portfolio import Portfolio, PortfolioSnapshot
from app.models.trade import Position
from app.engine.risk import risk_manager
from app.engine.signals import signal_generator
from app.config import settings

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])


@router.get("")
async def get_portfolio(db: AsyncSession = Depends(get_db)):
    """Get current portfolio state."""
    # Get or create portfolio
    result = await db.execute(select(Portfolio).limit(1))
    portfolio = result.scalar_one_or_none()

    if not portfolio:
        portfolio = Portfolio(
            total_capital=settings.initial_capital,
            available_cash=settings.initial_capital,
            trading_mode=settings.trading_mode,
        )
        db.add(portfolio)
        await db.commit()
        await db.refresh(portfolio)

    # Get open positions for sector breakdown
    pos_result = await db.execute(
        select(Position).where(Position.status == "open")
    )
    positions = pos_result.scalars().all()

    # Sector allocation
    sector_allocation = {}
    for p in positions:
        sector = p.sector or "Other"
        if sector not in sector_allocation:
            sector_allocation[sector] = 0
        sector_allocation[sector] += p.invested_amount

    # Convert to percentages
    total_invested = portfolio.invested_amount or 1
    sector_pct = {
        k: round((v / settings.initial_capital) * 100, 1)
        for k, v in sector_allocation.items()
    }

    # Portfolio heat
    heat = risk_manager.calculate_portfolio_heat(
        [
            {
                "entry_price": p.entry_price,
                "stop_loss": p.stop_loss,
                "quantity": p.quantity,
            }
            for p in positions
        ],
        settings.initial_capital,
    )

    # Withdrawal suggestion
    withdrawal = risk_manager.suggest_withdrawal(
        portfolio.total_capital,
        settings.initial_capital,
        portfolio.realized_pnl,
    )

    win_rate = 0
    if portfolio.total_trades > 0:
        win_rate = round((portfolio.win_count / portfolio.total_trades) * 100, 1)

    return {
        "total_capital": round(portfolio.total_capital, 2),
        "initial_capital": settings.initial_capital,
        "invested_amount": round(portfolio.invested_amount, 2),
        "available_cash": round(portfolio.available_cash, 2),
        "total_pnl": round(portfolio.total_pnl, 2),
        "total_pnl_pct": round(portfolio.total_pnl_pct, 2),
        "realized_pnl": round(portfolio.realized_pnl, 2),
        "unrealized_pnl": round(portfolio.unrealized_pnl, 2),
        "max_drawdown": round(portfolio.max_drawdown, 2),
        "total_trades": portfolio.total_trades,
        "win_count": portfolio.win_count,
        "loss_count": portfolio.loss_count,
        "win_rate": win_rate,
        "best_trade": round(portfolio.best_trade_pnl, 2),
        "worst_trade": round(portfolio.worst_trade_pnl, 2),
        "portfolio_heat": round(heat, 2),
        "trading_mode": portfolio.trading_mode,
        "open_positions": len(positions),
        "sector_allocation": sector_pct,
        "withdrawal_suggestion": withdrawal,
    }


@router.get("/pnl")
async def get_pnl_breakdown(db: AsyncSession = Depends(get_db)):
    """Get detailed P&L breakdown."""
    # Get all closed positions
    result = await db.execute(
        select(Position).where(Position.status.in_(["closed", "stopped_out"]))
    )
    closed = result.scalars().all()

    # Daily P&L
    daily_pnl = {}
    for p in closed:
        if p.closed_at:
            date_key = p.closed_at.strftime("%Y-%m-%d")
            if date_key not in daily_pnl:
                daily_pnl[date_key] = 0
            daily_pnl[date_key] += p.pnl or 0

    # By sector
    sector_pnl = {}
    for p in closed:
        sector = p.sector or "Other"
        if sector not in sector_pnl:
            sector_pnl[sector] = {"pnl": 0, "trades": 0, "wins": 0}
        sector_pnl[sector]["pnl"] += p.pnl or 0
        sector_pnl[sector]["trades"] += 1
        if (p.pnl or 0) > 0:
            sector_pnl[sector]["wins"] += 1

    return {
        "daily_pnl": [
            {"date": k, "pnl": round(v, 2)}
            for k, v in sorted(daily_pnl.items())
        ],
        "sector_pnl": sector_pnl,
        "total_realized": sum(p.pnl or 0 for p in closed),
    }


@router.get("/analytics")
async def get_analytics(db: AsyncSession = Depends(get_db)):
    """Get portfolio risk analytics."""
    result = await db.execute(
        select(Position).where(Position.status.in_(["closed", "stopped_out"]))
    )
    closed = result.scalars().all()

    if not closed:
        return {
            "sharpe_ratio": 0,
            "avg_win": 0,
            "avg_loss": 0,
            "profit_factor": 0,
            "avg_holding_days": 0,
            "best_trade": None,
            "worst_trade": None,
            "monthly_returns": [],
        }

    wins = [p for p in closed if (p.pnl or 0) > 0]
    losses = [p for p in closed if (p.pnl or 0) <= 0]

    avg_win = sum(p.pnl for p in wins) / len(wins) if wins else 0
    avg_loss = sum(abs(p.pnl) for p in losses) / len(losses) if losses else 0
    profit_factor = (
        sum(p.pnl for p in wins) / abs(sum(p.pnl for p in losses))
        if losses and sum(p.pnl for p in losses) != 0
        else 0
    )

    holding_days = []
    for p in closed:
        if p.opened_at and p.closed_at:
            days = (p.closed_at - p.opened_at).days
            holding_days.append(days)

    best = max(closed, key=lambda p: p.pnl or 0)
    worst = min(closed, key=lambda p: p.pnl or 0)

    return {
        "avg_win": round(avg_win, 2),
        "avg_loss": round(avg_loss, 2),
        "profit_factor": round(profit_factor, 2),
        "avg_holding_days": round(sum(holding_days) / len(holding_days), 1) if holding_days else 0,
        "best_trade": {
            "symbol": best.symbol,
            "pnl": best.pnl,
            "pnl_pct": best.pnl_pct,
        },
        "worst_trade": {
            "symbol": worst.symbol,
            "pnl": worst.pnl,
            "pnl_pct": worst.pnl_pct,
        },
    }


@router.post("/update")
async def update_positions(db: AsyncSession = Depends(get_db)):
    """Update all open positions with current prices."""
    await signal_generator.update_positions(db)
    return {"status": "updated"}
