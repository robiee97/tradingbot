"""Trade API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import Optional

from app.database import get_db
from app.models.trade import TradeSignal, Position
from app.engine.signals import signal_generator
from app.engine.scanner import market_scanner

router = APIRouter(prefix="/api/trades", tags=["trades"])


@router.get("/top5")
async def get_top_signals(db: AsyncSession = Depends(get_db)):
    """Get current Top 5 swing trade signals. Runs a fresh scan if needed."""
    # Check if we have recent signals
    result = await db.execute(
        select(TradeSignal)
        .where(TradeSignal.status == "active")
        .order_by(desc(TradeSignal.ai_score))
        .limit(5)
    )
    signals = result.scalars().all()

    if not signals:
        # Run fresh scan
        fresh_signals = await signal_generator.generate_signals(db, limit=5)
        return {"signals": fresh_signals, "source": "fresh_scan"}

    return {
        "signals": [
            {
                "id": s.id,
                "symbol": s.symbol,
                "asset_type": s.asset_type,
                "direction": s.direction,
                "sector": s.sector,
                "entry_price": s.entry_price,
                "stop_loss": s.stop_loss,
                "target_1": s.target_1,
                "target_2": s.target_2,
                "risk_reward": s.risk_reward,
                "quantity": s.quantity,
                "capital_allocation_pct": s.capital_allocation_pct,
                "expected_holding_days": s.expected_holding_days,
                "confidence": s.confidence,
                "ai_score": s.ai_score,
                "technical_score": s.technical_score,
                "momentum_score": s.momentum_score,
                "volume_score": s.volume_score,
                "trend_score": s.trend_score,
                "relative_strength_score": s.relative_strength_score,
                "thesis": s.thesis,
                "risk_level": s.risk_level,
                "exit_conditions": s.exit_conditions,
                "status": s.status,
                "created_at": s.created_at.isoformat() if s.created_at else None,
            }
            for s in signals
        ],
        "source": "cached",
    }


@router.post("/scan")
async def run_scan(db: AsyncSession = Depends(get_db)):
    """Force a fresh market scan and generate new signals."""
    signals = await signal_generator.generate_signals(db, limit=5)
    return {"signals": signals, "count": len(signals)}


@router.post("/execute/{signal_id}")
async def execute_trade(signal_id: int, db: AsyncSession = Depends(get_db)):
    """Execute a trade signal (paper trading mode)."""
    result = await signal_generator.execute_signal(db, signal_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Signal not found")
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.get("/positions")
async def get_open_positions(db: AsyncSession = Depends(get_db)):
    """Get all open positions."""
    result = await db.execute(
        select(Position)
        .where(Position.status == "open")
        .order_by(desc(Position.opened_at))
    )
    positions = result.scalars().all()

    return {
        "positions": [
            {
                "id": p.id,
                "symbol": p.symbol,
                "asset_type": p.asset_type,
                "sector": p.sector,
                "direction": p.direction,
                "entry_price": p.entry_price,
                "current_price": p.current_price,
                "stop_loss": p.stop_loss,
                "trailing_stop": p.trailing_stop,
                "target_1": p.target_1,
                "target_2": p.target_2,
                "quantity": p.quantity,
                "invested_amount": p.invested_amount,
                "pnl": p.pnl,
                "pnl_pct": p.pnl_pct,
                "status": p.status,
                "opened_at": p.opened_at.isoformat() if p.opened_at else None,
            }
            for p in positions
        ],
        "count": len(positions),
    }


@router.get("/closed")
async def get_closed_positions(db: AsyncSession = Depends(get_db)):
    """Get all closed positions (trade journal)."""
    result = await db.execute(
        select(Position)
        .where(Position.status.in_(["closed", "stopped_out"]))
        .order_by(desc(Position.closed_at))
        .limit(100)
    )
    positions = result.scalars().all()

    return {
        "positions": [
            {
                "id": p.id,
                "symbol": p.symbol,
                "asset_type": p.asset_type,
                "sector": p.sector,
                "direction": p.direction,
                "entry_price": p.entry_price,
                "exit_price": p.exit_price,
                "stop_loss": p.stop_loss,
                "target_1": p.target_1,
                "quantity": p.quantity,
                "invested_amount": p.invested_amount,
                "pnl": p.pnl,
                "pnl_pct": p.pnl_pct,
                "exit_reason": p.exit_reason,
                "opened_at": p.opened_at.isoformat() if p.opened_at else None,
                "closed_at": p.closed_at.isoformat() if p.closed_at else None,
            }
            for p in positions
        ],
        "count": len(positions),
    }


@router.post("/close/{position_id}")
async def close_position(
    position_id: int,
    exit_price: Optional[float] = None,
    db: AsyncSession = Depends(get_db),
):
    """Close an open position manually."""
    result = await signal_generator.close_position(
        db, position_id, exit_price, reason="manual"
    )
    if result is None:
        raise HTTPException(status_code=404, detail="Position not found or already closed")
    return result


@router.get("/history")
async def get_signal_history(
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    """Get historical trade signals."""
    result = await db.execute(
        select(TradeSignal)
        .order_by(desc(TradeSignal.created_at))
        .limit(limit)
    )
    signals = result.scalars().all()

    return {
        "signals": [
            {
                "id": s.id,
                "symbol": s.symbol,
                "direction": s.direction,
                "ai_score": s.ai_score,
                "confidence": s.confidence,
                "entry_price": s.entry_price,
                "status": s.status,
                "created_at": s.created_at.isoformat() if s.created_at else None,
            }
            for s in signals
        ],
    }
