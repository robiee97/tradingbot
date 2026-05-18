"""AI Scoring Engine — Ensemble model for trade quality scoring."""

import numpy as np
import pandas as pd
from typing import Optional
import logging
import json

logger = logging.getLogger(__name__)


class AIScorer:
    """Scores trade opportunities from 0-100 using an ensemble approach.
    
    Combines technical analysis scores with market regime context,
    relative strength analysis, and pattern recognition.
    """

    # Weight configuration for the ensemble scoring
    WEIGHTS = {
        "technical_momentum": 0.20,
        "trend_alignment": 0.20,
        "volume_confirmation": 0.15,
        "relative_strength": 0.15,
        "breakout_quality": 0.10,
        "risk_reward": 0.10,
        "market_regime": 0.10,
    }

    def __init__(self):
        self._regime_cache = None

    def score_opportunity(
        self,
        technical_data: dict,
        nifty_data: Optional[dict] = None,
        market_regime: str = "neutral",
    ) -> dict:
        """Score a trading opportunity from 0-100.
        
        Args:
            technical_data: Output from TechnicalAnalyzer.analyze()
            nifty_data: Technical data for NIFTY 50 (for relative strength)
            market_regime: Current market regime (bullish/bearish/sideways/volatile)
            
        Returns:
            Dict with composite score and component breakdowns.
        """
        if not technical_data:
            return {"total_score": 0, "confidence": 0}

        scores = {}

        # 1. Technical Momentum Score
        scores["technical_momentum"] = self._score_momentum(technical_data)

        # 2. Trend Alignment Score
        scores["trend_alignment"] = self._score_trend(technical_data)

        # 3. Volume Confirmation Score
        scores["volume_confirmation"] = self._score_volume(technical_data)

        # 4. Relative Strength Score
        scores["relative_strength"] = self._score_relative_strength(
            technical_data, nifty_data
        )

        # 5. Breakout Quality Score
        scores["breakout_quality"] = self._score_breakout(technical_data)

        # 6. Risk-Reward Score
        scores["risk_reward"] = self._score_risk_reward(technical_data)

        # 7. Market Regime Score
        scores["market_regime"] = self._score_regime(technical_data, market_regime)

        # Compute weighted total
        total_score = sum(
            scores[key] * self.WEIGHTS[key] for key in self.WEIGHTS
        )
        total_score = min(max(total_score, 0), 100)

        # Confidence is based on score consistency
        score_values = list(scores.values())
        score_std = np.std(score_values)
        confidence = max(0, min(100, total_score - score_std * 0.5))

        # Determine direction and trade type
        direction = self._determine_direction(technical_data, market_regime)
        risk_level = self._assess_risk_level(technical_data, total_score)

        return {
            "total_score": round(total_score, 1),
            "confidence": round(confidence, 1),
            "direction": direction,
            "risk_level": risk_level,
            "component_scores": {k: round(v, 1) for k, v in scores.items()},
        }

    def _score_momentum(self, data: dict) -> float:
        """Score based on RSI, MACD, Stochastic alignment."""
        score = 50.0
        rsi = data.get("rsi", 50)
        macd_hist = data.get("macd_histogram", 0)
        stoch_k = data.get("stoch_k", 50)

        # RSI sweet spot for swing entry (55-70 for buys)
        if 55 <= rsi <= 70:
            score += 25
        elif 45 <= rsi <= 55:
            score += 10
        elif 30 <= rsi <= 45:
            score += 15  # Mean reversion setup
        elif rsi > 75:
            score -= 15  # Overbought warning
        elif rsi < 25:
            score += 20  # Deep oversold bounce potential

        # MACD histogram
        if macd_hist > 0:
            score += 15
            if data.get("macd", 0) > data.get("macd_signal", 0):
                score += 5  # Confirmed crossover
        else:
            score -= 10

        # Stochastic
        if stoch_k and 20 <= stoch_k <= 80:
            score += 5

        return min(max(score, 0), 100)

    def _score_trend(self, data: dict) -> float:
        """Score based on EMA alignment and trend strength."""
        score = 50.0
        price = data.get("current_price", 0)
        ema_9 = data.get("ema_9", 0)
        ema_20 = data.get("ema_20", 0)
        ema_50 = data.get("ema_50", 0)
        sma_200 = data.get("sma_200")
        adx = data.get("adx", 0)

        # Perfect EMA alignment (9 > 20 > 50)
        if ema_9 > ema_20 > ema_50:
            score += 20
        elif ema_9 > ema_20:
            score += 10

        # Price above key MAs
        if price > ema_20:
            score += 10
        if price > ema_50:
            score += 5
        if sma_200 and price > sma_200:
            score += 5

        # ADX trend strength
        if adx > 25:
            score += 10  # Strong trend
        elif adx > 20:
            score += 5
        elif adx < 15:
            score -= 10  # No trend

        return min(max(score, 0), 100)

    def _score_volume(self, data: dict) -> float:
        """Score based on volume analysis."""
        score = 50.0
        vol_ratio = data.get("volume_ratio", 1.0)

        if vol_ratio > 2.5:
            score += 30  # Exceptional volume
        elif vol_ratio > 2.0:
            score += 25
        elif vol_ratio > 1.5:
            score += 15
        elif vol_ratio > 1.2:
            score += 8
        elif vol_ratio < 0.5:
            score -= 20  # Dead volume

        return min(max(score, 0), 100)

    def _score_relative_strength(
        self, data: dict, nifty_data: Optional[dict]
    ) -> float:
        """Score relative strength vs NIFTY 50."""
        score = 50.0

        if nifty_data is None:
            return score

        stock_change_20d = data.get("change_20d", 0)
        nifty_change_20d = nifty_data.get("change_20d", 0)

        # Relative performance
        relative_perf = stock_change_20d - nifty_change_20d

        if relative_perf > 10:
            score += 30
        elif relative_perf > 5:
            score += 20
        elif relative_perf > 2:
            score += 10
        elif relative_perf < -5:
            score -= 15
        elif relative_perf < -10:
            score -= 25

        return min(max(score, 0), 100)

    def _score_breakout(self, data: dict) -> float:
        """Score breakout quality."""
        score = 50.0

        if data.get("is_breakout", False):
            score += 25
            # Volume-confirmed breakout
            if data.get("volume_ratio", 1) > 1.5:
                score += 15
            # RSI confirms (not overbought)
            rsi = data.get("rsi", 50)
            if 55 <= rsi <= 75:
                score += 10

        # Price near resistance break
        price = data.get("current_price", 0)
        r1 = data.get("resistance_1", 0)
        if r1 > 0 and price > r1:
            score += 10

        return min(max(score, 0), 100)

    def _score_risk_reward(self, data: dict) -> float:
        """Score potential risk-reward setup."""
        score = 50.0
        price = data.get("current_price", 0)
        atr = data.get("atr", 0)
        s1 = data.get("support_1", 0)
        r1 = data.get("resistance_1", 0)

        if price > 0 and atr > 0:
            # ATR-based potential (lower ATR% = tighter stop = better R:R)
            atr_pct = data.get("atr_pct", 0)
            if 1.0 <= atr_pct <= 3.0:
                score += 15  # Good volatility
            elif atr_pct > 5.0:
                score -= 10  # Too volatile

        # Room to run
        if r1 > 0 and s1 > 0 and price > 0:
            upside = (r1 - price) / price * 100
            downside = (price - s1) / price * 100
            if downside > 0:
                rr = upside / downside
                if rr > 3:
                    score += 25
                elif rr > 2:
                    score += 15
                elif rr > 1.5:
                    score += 8

        return min(max(score, 0), 100)

    def _score_regime(self, data: dict, regime: str) -> float:
        """Adjust score based on market regime."""
        score = 50.0

        if regime == "bullish":
            score += 25
        elif regime == "bearish":
            score -= 15
            # But mean reversion setups can work
            if data.get("rsi", 50) < 30:
                score += 20
        elif regime == "volatile":
            score -= 10
        elif regime == "sideways":
            # Range trading OK
            score += 5

        return min(max(score, 0), 100)

    def _determine_direction(self, data: dict, regime: str) -> str:
        """Determine if this is a BUY or SELL setup."""
        buy_signals = 0
        sell_signals = 0

        # Trend
        if data.get("current_price", 0) > data.get("ema_20", 0):
            buy_signals += 1
        else:
            sell_signals += 1

        # RSI
        rsi = data.get("rsi", 50)
        if rsi > 55:
            buy_signals += 1
        elif rsi < 40:
            sell_signals += 1

        # MACD
        if data.get("macd_histogram", 0) > 0:
            buy_signals += 1
        else:
            sell_signals += 1

        # Market regime
        if regime == "bullish":
            buy_signals += 1
        elif regime == "bearish":
            sell_signals += 1

        return "BUY" if buy_signals >= sell_signals else "SELL"

    def _assess_risk_level(self, data: dict, score: float) -> str:
        """Assess risk level of the trade."""
        atr_pct = data.get("atr_pct", 2)
        rsi = data.get("rsi", 50)

        risk_score = 0
        if atr_pct > 4:
            risk_score += 2
        elif atr_pct > 3:
            risk_score += 1

        if rsi > 75 or rsi < 25:
            risk_score += 1

        if score < 50:
            risk_score += 1

        if risk_score >= 3:
            return "High"
        elif risk_score >= 1:
            return "Medium"
        return "Low"

    def generate_thesis(
        self,
        symbol: str,
        technical_data: dict,
        ai_result: dict,
        market_regime: str,
    ) -> str:
        """Generate human-readable trade thesis."""
        direction = ai_result.get("direction", "BUY")
        score = ai_result.get("total_score", 0)
        components = ai_result.get("component_scores", {})

        thesis_parts = []

        # Direction
        thesis_parts.append(
            f"{symbol} shows a {'bullish' if direction == 'BUY' else 'bearish'} setup "
            f"with an AI confidence score of {score:.0f}/100."
        )

        # Trend
        price = technical_data.get("current_price", 0)
        ema_20 = technical_data.get("ema_20", 0)
        ema_50 = technical_data.get("ema_50", 0)
        if price > ema_20 > ema_50:
            thesis_parts.append(
                f"Price (₹{price:.2f}) is trading above the 20 EMA (₹{ema_20:.2f}) "
                f"and 50 EMA (₹{ema_50:.2f}), confirming an uptrend."
            )
        elif price > ema_20:
            thesis_parts.append(
                f"Price is above the 20 EMA, indicating short-term bullish momentum."
            )

        # RSI
        rsi = technical_data.get("rsi", 50)
        if 55 <= rsi <= 70:
            thesis_parts.append(f"RSI at {rsi:.1f} is in the bullish momentum zone.")
        elif rsi < 35:
            thesis_parts.append(f"RSI at {rsi:.1f} indicates oversold conditions — potential reversal.")
        elif rsi > 75:
            thesis_parts.append(f"RSI at {rsi:.1f} is overbought — caution advised.")

        # MACD
        if technical_data.get("macd_histogram", 0) > 0:
            thesis_parts.append("MACD histogram is positive, confirming bullish momentum.")

        # Volume
        vol_ratio = technical_data.get("volume_ratio", 1)
        if vol_ratio > 1.5:
            thesis_parts.append(
                f"Volume is {vol_ratio:.1f}x the 20-day average, showing strong institutional interest."
            )

        # Breakout
        if technical_data.get("is_breakout"):
            thesis_parts.append("Stock is breaking out of a multi-week resistance level.")

        # Market regime context
        thesis_parts.append(f"Market regime: {market_regime.upper()}.")

        return " ".join(thesis_parts)

    def generate_exit_conditions(self, direction: str, technical_data: dict) -> str:
        """Generate exit condition text."""
        conditions = []
        atr = technical_data.get("atr", 0)
        price = technical_data.get("current_price", 0)

        if direction == "BUY":
            conditions.append(f"Exit if price closes below 20 EMA (₹{technical_data.get('ema_20', 0):.2f})")
            conditions.append(f"Exit if RSI drops below 40")
            conditions.append(f"Trail stop loss using 2x ATR (₹{atr * 2:.2f})")
            conditions.append(f"Book partial profits at Target 1, trail remaining")
        else:
            conditions.append(f"Exit if price closes above 20 EMA")
            conditions.append(f"Exit if RSI rises above 60")

        conditions.append("Exit on MACD bearish crossover with volume confirmation")
        conditions.append("Maximum holding period: 30 trading days")

        return " | ".join(conditions)


# Singleton
ai_scorer = AIScorer()
