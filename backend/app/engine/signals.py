"""Signal Generator — Produces actionable trade signals and stores them."""

import logging
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.models.trade import TradeSignal, Position
from app.models.portfolio import Portfolio
from app.engine.scanner import market_scanner
from app.engine.risk import risk_manager
from app.config import settings

logger = logging.getLogger(__name__)


class SignalGenerator:
    """Generates and manages trade signals from scanner results."""

    async def generate_signals(
        self,
        db: AsyncSession,
        limit: int = 5,
    ) -> list[dict]:
        """Run scan and generate Top N trade signals.
        
        Stores signals in database and returns them.
        """
        # Get portfolio state
        portfolio = await self._get_or_create_portfolio(db)
        capital = portfolio.available_cash

        # Run market scan
        opportunities = await market_scanner.scan_stocks(
            limit=limit,
            capital=capital,
        )

        # Store as signals
        signals = []
        for opp in opportunities:
            signal = TradeSignal(
                symbol=opp["symbol"],
                asset_type=opp["asset_type"],
                direction=opp["direction"],
                sector=opp["sector"],
                entry_price=opp["entry_price"],
                stop_loss=opp["stop_loss"],
                target_1=opp["target_1"],
                target_2=opp["target_2"],
                current_price=opp["current_price"],
                risk_reward=opp["risk_reward"],
                quantity=opp["quantity"],
                capital_allocation_pct=opp["capital_allocation_pct"],
                expected_holding_days=opp["expected_holding_days"],
                confidence=opp["confidence"],
                ai_score=opp["ai_score"],
                technical_score=opp["technical_score"],
                momentum_score=opp["momentum_score"],
                volume_score=opp["volume_score"],
                trend_score=opp["trend_score"],
                relative_strength_score=opp["relative_strength_score"],
                thesis=opp["thesis"],
                risk_level=opp["risk_level"],
                exit_conditions=opp["exit_conditions"],
                status="active",
                is_paper=True,
                expires_at=datetime.utcnow() + timedelta(days=3),
            )
            db.add(signal)
            signals.append(opp)

        await db.commit()
        logger.info(f"Generated {len(signals)} trade signals")
        return signals

    async def execute_signal(
        self,
        db: AsyncSession,
        signal_id: int,
    ) -> Optional[dict]:
        """Execute a trade signal (paper mode)."""
        # Get signal
        result = await db.execute(
            select(TradeSignal).where(TradeSignal.id == signal_id)
        )
        signal = result.scalar_one_or_none()
        if not signal:
            return None

        if signal.status != "active":
            return {"error": f"Signal is {signal.status}, cannot execute"}

        # Get portfolio
        portfolio = await self._get_or_create_portfolio(db)

        # Check available capital
        invested_amount = signal.entry_price * signal.quantity
        if invested_amount > portfolio.available_cash:
            # Reduce quantity to fit available cash
            signal.quantity = int(portfolio.available_cash / signal.entry_price)
            invested_amount = signal.entry_price * signal.quantity

        if signal.quantity <= 0:
            return {"error": "Insufficient capital"}

        # Create position
        position = Position(
            signal_id=signal.id,
            symbol=signal.symbol,
            asset_type=signal.asset_type,
            sector=signal.sector,
            direction=signal.direction,
            entry_price=signal.entry_price,
            current_price=signal.entry_price,
            stop_loss=signal.stop_loss,
            trailing_stop=signal.stop_loss,
            target_1=signal.target_1,
            target_2=signal.target_2,
            quantity=signal.quantity,
            invested_amount=invested_amount,
            pnl=0,
            pnl_pct=0,
            status="open",
            is_paper=True,
        )
        db.add(position)

        # Update signal status
        signal.status = "executed"

        # Update portfolio
        portfolio.invested_amount += invested_amount
        portfolio.available_cash -= invested_amount
        portfolio.total_trades += 1

        await db.commit()

        return {
            "position_id": position.id,
            "symbol": position.symbol,
            "direction": position.direction,
            "quantity": position.quantity,
            "entry_price": position.entry_price,
            "invested": invested_amount,
            "stop_loss": position.stop_loss,
            "target_1": position.target_1,
        }

    async def close_position(
        self,
        db: AsyncSession,
        position_id: int,
        exit_price: Optional[float] = None,
        reason: str = "manual",
    ) -> Optional[dict]:
        """Close an open position."""
        result = await db.execute(
            select(Position).where(Position.id == position_id)
        )
        position = result.scalar_one_or_none()
        if not position or position.status != "open":
            return None

        # Use current price if exit_price not provided
        if exit_price is None:
            from app.data.providers import data_provider
            exit_price = await data_provider.get_current_price(position.symbol)
            if exit_price is None:
                exit_price = position.current_price or position.entry_price

        # Calculate P&L
        if position.direction == "BUY":
            pnl = (exit_price - position.entry_price) * position.quantity
        else:
            pnl = (position.entry_price - exit_price) * position.quantity

        pnl_pct = (pnl / position.invested_amount) * 100 if position.invested_amount > 0 else 0

        # Update position
        position.exit_price = exit_price
        position.pnl = round(pnl, 2)
        position.pnl_pct = round(pnl_pct, 2)
        position.status = "closed"
        position.exit_reason = reason
        position.closed_at = datetime.utcnow()

        # Update portfolio
        portfolio = await self._get_or_create_portfolio(db)
        portfolio.invested_amount -= position.invested_amount
        portfolio.available_cash += position.invested_amount + pnl
        portfolio.total_capital = portfolio.available_cash + portfolio.invested_amount
        portfolio.realized_pnl += pnl
        portfolio.total_pnl = portfolio.realized_pnl + portfolio.unrealized_pnl

        if pnl > 0:
            portfolio.win_count += 1
            portfolio.best_trade_pnl = max(portfolio.best_trade_pnl, pnl)
        else:
            portfolio.loss_count += 1
            portfolio.worst_trade_pnl = min(portfolio.worst_trade_pnl, pnl)

        portfolio.total_pnl_pct = (
            (portfolio.total_pnl / settings.initial_capital) * 100
        )

        await db.commit()

        return {
            "position_id": position.id,
            "symbol": position.symbol,
            "pnl": position.pnl,
            "pnl_pct": position.pnl_pct,
            "exit_price": exit_price,
            "exit_reason": reason,
        }

    async def update_positions(self, db: AsyncSession):
        """Update all open positions with current prices and check stops/targets."""
        from app.data.providers import data_provider

        result = await db.execute(
            select(Position).where(Position.status == "open")
        )
        positions = result.scalars().all()

        for pos in positions:
            try:
                current_price = await data_provider.get_current_price(pos.symbol)
                if current_price is None:
                    continue

                pos.current_price = current_price

                # Calculate P&L
                if pos.direction == "BUY":
                    pos.pnl = round((current_price - pos.entry_price) * pos.quantity, 2)
                else:
                    pos.pnl = round((pos.entry_price - current_price) * pos.quantity, 2)

                pos.pnl_pct = round(
                    (pos.pnl / pos.invested_amount) * 100 if pos.invested_amount > 0 else 0,
                    2,
                )

                # Track max P&L and drawdown
                pos.max_pnl = max(pos.max_pnl or 0, pos.pnl)
                if pos.max_pnl > 0:
                    pos.max_drawdown = min(
                        pos.max_drawdown or 0,
                        pos.pnl - pos.max_pnl,
                    )

                # Check stop loss
                if pos.direction == "BUY" and current_price <= pos.stop_loss:
                    await self.close_position(db, pos.id, current_price, "stop_loss")
                    continue
                elif pos.direction == "SELL" and current_price >= pos.stop_loss:
                    await self.close_position(db, pos.id, current_price, "stop_loss")
                    continue

                # Check trailing stop
                if pos.trailing_stop:
                    if pos.direction == "BUY" and current_price <= pos.trailing_stop:
                        await self.close_position(db, pos.id, current_price, "trailing_stop")
                        continue

                # Update trailing stop
                if pos.pnl > 0 and pos.direction == "BUY":
                    new_trail = current_price - (pos.entry_price - pos.stop_loss) * 0.75
                    if new_trail > (pos.trailing_stop or 0):
                        pos.trailing_stop = round(new_trail, 2)

                # Check target
                if pos.direction == "BUY" and current_price >= pos.target_1:
                    # Partial exit at T1 could be implemented here
                    pass

            except Exception as e:
                logger.error(f"Error updating position {pos.id}: {e}")

        # Update portfolio unrealized P&L
        portfolio = await self._get_or_create_portfolio(db)
        total_unrealized = sum(p.pnl or 0 for p in positions if p.status == "open")
        portfolio.unrealized_pnl = total_unrealized
        portfolio.total_pnl = portfolio.realized_pnl + portfolio.unrealized_pnl
        portfolio.total_pnl_pct = (portfolio.total_pnl / settings.initial_capital) * 100
        portfolio.total_capital = portfolio.available_cash + portfolio.invested_amount + total_unrealized

        await db.commit()

    async def _get_or_create_portfolio(self, db: AsyncSession) -> Portfolio:
        """Get existing portfolio or create a new one."""
        result = await db.execute(select(Portfolio).limit(1))
        portfolio = result.scalar_one_or_none()

        if not portfolio:
            portfolio = Portfolio(
                total_capital=settings.initial_capital,
                invested_amount=0,
                available_cash=settings.initial_capital,
                trading_mode=settings.trading_mode,
            )
            db.add(portfolio)
            await db.commit()
            await db.refresh(portfolio)

        return portfolio


# Singleton
signal_generator = SignalGenerator()
