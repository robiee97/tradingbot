"""Backtest API endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.engine.backtest import backtest_engine
from app.models.market import BacktestResult
import json

router = APIRouter(prefix="/api/backtest", tags=["backtest"])


class BacktestRequest(BaseModel):
    symbol: str = "RELIANCE"
    strategy: str = "swing_momentum"
    period: str = "2y"
    initial_capital: float = 300000.0
    risk_per_trade: float = 0.02


@router.post("/run")
async def run_backtest(
    request: BacktestRequest,
    db: AsyncSession = Depends(get_db),
):
    """Run a backtest for the given parameters."""
    result = await backtest_engine.run_backtest(
        symbol=request.symbol,
        strategy=request.strategy,
        period=request.period,
        initial_capital=request.initial_capital,
        risk_per_trade=request.risk_per_trade,
    )

    if "error" in result:
        return result

    # Store result in database
    bt_result = BacktestResult(
        strategy_name=request.strategy,
        params_json=json.dumps({
            "symbol": request.symbol,
            "period": request.period,
            "risk_per_trade": request.risk_per_trade,
        }),
        symbol=request.symbol,
        start_date=result.get("start_date", ""),
        end_date=result.get("end_date", ""),
        total_return=result["total_return"],
        total_return_pct=result["total_return_pct"],
        cagr=result.get("cagr", 0),
        sharpe_ratio=result.get("sharpe_ratio", 0),
        max_drawdown=result["max_drawdown"],
        max_drawdown_pct=result["max_drawdown_pct"],
        win_rate=result["win_rate"],
        profit_factor=result.get("profit_factor", 0),
        total_trades=result["total_trades"],
        avg_holding_days=result.get("avg_holding_days", 0),
        equity_curve_json=json.dumps(result.get("equity_curve", [])),
        trades_json=json.dumps(result.get("trades", [])),
    )
    db.add(bt_result)
    await db.commit()

    return result


@router.get("/results")
async def get_backtest_results(
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """Get historical backtest results."""
    result = await db.execute(
        select(BacktestResult)
        .order_by(desc(BacktestResult.run_at))
        .limit(limit)
    )
    results = result.scalars().all()

    return {
        "results": [
            {
                "id": r.id,
                "strategy": r.strategy_name,
                "symbol": r.symbol,
                "total_return_pct": r.total_return_pct,
                "sharpe_ratio": r.sharpe_ratio,
                "max_drawdown_pct": r.max_drawdown_pct,
                "win_rate": r.win_rate,
                "total_trades": r.total_trades,
                "run_at": r.run_at.isoformat() if r.run_at else None,
            }
            for r in results
        ],
    }
