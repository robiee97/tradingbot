"""Risk Management Module — Position sizing, stop loss, and portfolio risk."""

import numpy as np
from typing import Optional
import logging

from app.config import settings

logger = logging.getLogger(__name__)


class RiskManager:
    """Manages trade sizing, stop loss, and portfolio-level risk."""

    def __init__(self):
        self.max_risk_per_trade = settings.max_risk_per_trade  # 2%
        self.max_sector_exposure = settings.max_sector_exposure  # 30%
        self.max_portfolio_heat = settings.max_portfolio_heat  # 6%
        self.max_single_position = 0.20  # 20% of capital in one stock
        self.max_positions = 10  # Max simultaneous positions

    def calculate_position_size(
        self,
        capital: float,
        entry_price: float,
        stop_loss: float,
        current_positions: int = 0,
        sector_exposure: float = 0.0,
        portfolio_heat: float = 0.0,
        confidence: float = 50.0,
    ) -> dict:
        """Calculate optimal position size based on risk parameters.
        
        Returns dict with quantity, invested amount, risk amount, and allocation.
        """
        if entry_price <= 0 or stop_loss <= 0 or capital <= 0:
            return {"quantity": 0, "invested": 0, "risk_amount": 0, "allocation_pct": 0}

        # Risk per share
        risk_per_share = abs(entry_price - stop_loss)
        if risk_per_share <= 0:
            return {"quantity": 0, "invested": 0, "risk_amount": 0, "allocation_pct": 0}

        # Base risk budget (1.5-2% of capital)
        risk_budget = capital * self.max_risk_per_trade

        # Adjust risk based on confidence
        confidence_multiplier = 0.5 + (confidence / 100) * 0.5  # 0.5x to 1.0x
        adjusted_risk_budget = risk_budget * confidence_multiplier

        # Adjust for portfolio heat (reduce if already exposed)
        if portfolio_heat > self.max_portfolio_heat * 0.5:
            heat_factor = 1 - (portfolio_heat / self.max_portfolio_heat) * 0.5
            adjusted_risk_budget *= max(heat_factor, 0.3)

        # Adjust for number of positions
        if current_positions >= self.max_positions - 1:
            adjusted_risk_budget *= 0.5

        # Calculate quantity
        raw_quantity = adjusted_risk_budget / risk_per_share
        invested_amount = raw_quantity * entry_price

        # Cap position size at max_single_position
        max_investment = capital * self.max_single_position
        if invested_amount > max_investment:
            raw_quantity = max_investment / entry_price

        # Round down to integer
        quantity = max(1, int(raw_quantity))
        invested_amount = quantity * entry_price
        risk_amount = quantity * risk_per_share
        allocation_pct = (invested_amount / capital) * 100

        return {
            "quantity": quantity,
            "invested": round(invested_amount, 2),
            "risk_amount": round(risk_amount, 2),
            "risk_pct": round((risk_amount / capital) * 100, 2),
            "allocation_pct": round(allocation_pct, 2),
        }

    def calculate_stop_loss(
        self,
        entry_price: float,
        atr: float,
        direction: str = "BUY",
        atr_multiplier: float = 2.0,
        support_level: Optional[float] = None,
    ) -> float:
        """Calculate ATR-based stop loss level.
        
        Uses max of ATR-based stop and support level (if available).
        """
        atr_stop = atr * atr_multiplier

        if direction == "BUY":
            sl = entry_price - atr_stop
            # If we have a support level, use the tighter stop
            if support_level and support_level > 0:
                support_sl = support_level * 0.995  # Slight buffer below support
                sl = max(sl, support_sl)
        else:
            sl = entry_price + atr_stop
            if support_level and support_level > 0:
                sl = min(sl, support_level * 1.005)

        return round(sl, 2)

    def calculate_targets(
        self,
        entry_price: float,
        stop_loss: float,
        direction: str = "BUY",
        resistance_1: Optional[float] = None,
        resistance_2: Optional[float] = None,
    ) -> tuple[float, float, float]:
        """Calculate target levels and risk-reward ratio.
        
        Returns (target_1, target_2, risk_reward_ratio).
        """
        risk = abs(entry_price - stop_loss)

        if direction == "BUY":
            # Target 1: 2x risk-reward
            t1 = entry_price + (risk * 2.0)
            # Target 2: 3x risk-reward
            t2 = entry_price + (risk * 3.5)

            # Adjust targets if resistance levels are available
            if resistance_1 and resistance_1 > entry_price:
                t1 = min(t1, resistance_1)
            if resistance_2 and resistance_2 > entry_price:
                t2 = max(t2, resistance_2)
        else:
            t1 = entry_price - (risk * 2.0)
            t2 = entry_price - (risk * 3.5)

        # Calculate R:R
        reward = abs(t1 - entry_price)
        rr = round(reward / risk, 2) if risk > 0 else 0

        return round(t1, 2), round(t2, 2), rr

    def calculate_trailing_stop(
        self,
        entry_price: float,
        current_price: float,
        initial_stop: float,
        atr: float,
        direction: str = "BUY",
    ) -> float:
        """Calculate trailing stop loss level.
        
        Trails by 2x ATR from highest price reached.
        """
        trail_distance = atr * 1.5

        if direction == "BUY":
            trailing_sl = current_price - trail_distance
            # Never lower the stop
            return max(trailing_sl, initial_stop)
        else:
            trailing_sl = current_price + trail_distance
            return min(trailing_sl, initial_stop)

    def estimate_holding_days(
        self,
        atr_pct: float,
        confidence: float,
    ) -> int:
        """Estimate expected holding period based on volatility."""
        # Higher volatility = shorter hold, higher confidence = can hold longer
        base_days = 10
        vol_factor = max(0.3, 1 - (atr_pct / 10))
        conf_factor = confidence / 100

        days = int(base_days * vol_factor + 5 * conf_factor)
        return min(max(days, 3), 30)  # Clamp between 3-30 days

    def check_sector_limit(
        self,
        sector: str,
        sector_allocations: dict[str, float],
        proposed_allocation: float,
    ) -> bool:
        """Check if adding a position exceeds sector concentration limits."""
        current_exposure = sector_allocations.get(sector, 0)
        return (current_exposure + proposed_allocation) <= self.max_sector_exposure * 100

    def calculate_portfolio_heat(
        self,
        positions: list[dict],
        capital: float,
    ) -> float:
        """Calculate total portfolio risk exposure (heat).
        
        Heat = sum of (risk per trade / capital) for all open positions.
        """
        total_risk = sum(
            abs(p.get("entry_price", 0) - p.get("stop_loss", 0)) * p.get("quantity", 0)
            for p in positions
        )
        return (total_risk / capital) * 100 if capital > 0 else 0

    def suggest_withdrawal(
        self,
        total_capital: float,
        initial_capital: float,
        total_pnl: float,
    ) -> dict:
        """Suggest withdrawal amount after profit booking."""
        if total_pnl <= 0:
            return {"withdraw": 0, "reason": "No profits to withdraw yet."}

        profit_pct = (total_pnl / initial_capital) * 100

        if profit_pct > 20:
            withdraw = total_pnl * 0.50
            reason = f"Profits exceed 20%. Withdraw 50% (₹{withdraw:,.0f}) to lock in gains."
        elif profit_pct > 10:
            withdraw = total_pnl * 0.30
            reason = f"Healthy profits of {profit_pct:.1f}%. Withdraw 30% (₹{withdraw:,.0f})."
        elif profit_pct > 5:
            withdraw = total_pnl * 0.20
            reason = f"Good start with {profit_pct:.1f}% profit. Consider withdrawing 20%."
        else:
            withdraw = 0
            reason = "Let profits compound. Withdraw after 5%+ gain."

        return {
            "withdraw": round(withdraw, 2),
            "remaining_capital": round(total_capital - withdraw, 2),
            "reason": reason,
        }


# Singleton
risk_manager = RiskManager()
