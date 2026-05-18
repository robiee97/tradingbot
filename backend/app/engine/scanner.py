"""Market Scanner — Scans NSE stocks and generates ranked opportunities."""

import asyncio
import logging
from datetime import datetime
from typing import Optional

import pandas as pd
import numpy as np

from app.data.providers import data_provider
from app.data.universe import (
    NSE_FNO_STOCKS, NSE_ETFS, INDICES, get_sector, get_yfinance_symbol
)
from app.engine.technical import technical_analyzer
from app.engine.ai_scorer import ai_scorer
from app.engine.risk import risk_manager
from app.config import settings

logger = logging.getLogger(__name__)


class MarketScanner:
    """Scans NSE market and ranks trading opportunities."""

    def __init__(self):
        self.last_scan_time: Optional[datetime] = None
        self.last_scan_results: list[dict] = []
        self._nifty_data: Optional[dict] = None
        self._market_regime: str = "neutral"

    async def detect_market_regime(self) -> dict:
        """Detect current market regime using NIFTY 50 and India VIX."""
        regime_data = {
            "regime": "neutral",
            "nifty_trend": "flat",
            "nifty_price": 0,
            "nifty_change_pct": 0,
            "india_vix": 0,
            "breadth_pct": 50,
        }

        try:
            # Fetch NIFTY 50 data
            nifty_df = await data_provider.fetch_index_data("NIFTY50", period="6mo")
            if nifty_df is not None and len(nifty_df) > 50:
                nifty_analysis = technical_analyzer.analyze(nifty_df)
                self._nifty_data = nifty_analysis

                price = nifty_analysis.get("current_price", 0)
                ema_20 = nifty_analysis.get("ema_20", 0)
                ema_50 = nifty_analysis.get("ema_50", 0)
                rsi = nifty_analysis.get("rsi", 50)
                adx = nifty_analysis.get("adx", 0)
                change_20d = nifty_analysis.get("change_20d", 0)

                regime_data["nifty_price"] = price
                regime_data["nifty_change_pct"] = nifty_analysis.get("change_1d", 0)

                # Trend determination
                if price > ema_20 > ema_50 and change_20d > 2:
                    regime_data["nifty_trend"] = "up"
                elif price < ema_20 < ema_50 and change_20d < -2:
                    regime_data["nifty_trend"] = "down"
                else:
                    regime_data["nifty_trend"] = "flat"

            # Fetch India VIX
            vix = await data_provider.get_india_vix()
            if vix:
                regime_data["india_vix"] = vix

            # Determine regime
            nifty_trend = regime_data["nifty_trend"]
            vix_level = regime_data.get("india_vix", 15)

            if vix_level > 25:
                regime_data["regime"] = "volatile"
            elif nifty_trend == "up" and vix_level < 18:
                regime_data["regime"] = "bullish"
            elif nifty_trend == "down":
                regime_data["regime"] = "bearish"
            else:
                regime_data["regime"] = "sideways"

            self._market_regime = regime_data["regime"]

        except Exception as e:
            logger.error(f"Error detecting market regime: {e}")

        return regime_data

    async def scan_stocks(
        self,
        symbols: Optional[list[str]] = None,
        limit: int = 5,
        capital: float = None,
    ) -> list[dict]:
        """Scan stocks and return top opportunities ranked by AI score.
        
        Args:
            symbols: List of symbols to scan (defaults to F&O stocks)
            limit: Number of top results to return
            capital: Available capital for position sizing
            
        Returns:
            List of trade opportunity dicts, sorted by AI score
        """
        if capital is None:
            capital = settings.initial_capital

        if symbols is None:
            symbols = NSE_FNO_STOCKS[:30]  # Top 30 most liquid for speed

        logger.info(f"Starting market scan for {len(symbols)} symbols...")

        # Step 1: Detect market regime
        regime_data = await self.detect_market_regime()
        regime = regime_data["regime"]
        logger.info(f"Market regime: {regime}")

        # Step 2: Fetch data in batches (to avoid rate limiting)
        batch_size = 20
        all_data: dict[str, pd.DataFrame] = {}
        for i in range(0, len(symbols), batch_size):
            batch = symbols[i:i + batch_size]
            batch_data = await data_provider.fetch_batch_ohlcv(batch, period="6mo")
            all_data.update(batch_data)
            if i + batch_size < len(symbols):
                await asyncio.sleep(0.5)  # Rate limit courtesy

        logger.info(f"Fetched data for {len(all_data)} symbols")

        # Step 3: Analyze each stock
        opportunities = []
        for symbol, df in all_data.items():
            try:
                # Technical analysis
                ta_data = technical_analyzer.analyze(df)
                if not ta_data:
                    continue

                # Filter: Skip low volume stocks
                if ta_data.get("avg_volume", 0) < 100000:
                    continue

                # AI scoring
                ai_result = ai_scorer.score_opportunity(
                    technical_data=ta_data,
                    nifty_data=self._nifty_data,
                    market_regime=regime,
                )

                if ai_result["total_score"] < 40:
                    continue  # Skip low-quality setups

                # Risk calculations
                direction = ai_result["direction"]
                entry_price = ta_data["current_price"]
                atr = ta_data.get("atr", 0)

                stop_loss = risk_manager.calculate_stop_loss(
                    entry_price=entry_price,
                    atr=atr,
                    direction=direction,
                    support_level=ta_data.get("support_1"),
                )

                target_1, target_2, risk_reward = risk_manager.calculate_targets(
                    entry_price=entry_price,
                    stop_loss=stop_loss,
                    direction=direction,
                    resistance_1=ta_data.get("resistance_1"),
                    resistance_2=ta_data.get("resistance_2"),
                )

                # Skip if risk-reward is poor
                if risk_reward < 1.5:
                    continue

                # Position sizing
                position = risk_manager.calculate_position_size(
                    capital=capital,
                    entry_price=entry_price,
                    stop_loss=stop_loss,
                    confidence=ai_result["confidence"],
                )

                if position["quantity"] == 0:
                    continue

                # Holding period estimate
                holding_days = risk_manager.estimate_holding_days(
                    atr_pct=ta_data.get("atr_pct", 2),
                    confidence=ai_result["confidence"],
                )

                # Generate thesis
                thesis = ai_scorer.generate_thesis(
                    symbol=symbol,
                    technical_data=ta_data,
                    ai_result=ai_result,
                    market_regime=regime,
                )

                exit_conditions = ai_scorer.generate_exit_conditions(
                    direction=direction,
                    technical_data=ta_data,
                )

                # Determine asset type
                asset_type = "ETF" if symbol in NSE_ETFS else "Stock"

                opportunity = {
                    "symbol": symbol,
                    "asset_type": asset_type,
                    "sector": get_sector(symbol),
                    "direction": direction,
                    "entry_price": round(entry_price, 2),
                    "stop_loss": stop_loss,
                    "target_1": target_1,
                    "target_2": target_2,
                    "risk_reward": risk_reward,
                    "quantity": position["quantity"],
                    "invested_amount": position["invested"],
                    "capital_allocation_pct": position["allocation_pct"],
                    "risk_amount": position["risk_amount"],
                    "risk_pct": position["risk_pct"],
                    "expected_holding_days": holding_days,
                    "confidence": ai_result["confidence"],
                    "ai_score": ai_result["total_score"],
                    "risk_level": ai_result["risk_level"],
                    "thesis": thesis,
                    "exit_conditions": exit_conditions,
                    # Component scores
                    "technical_score": ta_data.get("trend_score", 50),
                    "momentum_score": ta_data.get("momentum_score", 50),
                    "volume_score": ta_data.get("volume_score", 50),
                    "relative_strength_score": ai_result["component_scores"].get("relative_strength", 50),
                    "trend_score": ai_result["component_scores"].get("trend_alignment", 50),
                    # Technical details for charts
                    "current_price": entry_price,
                    "rsi": ta_data.get("rsi", 50),
                    "macd_histogram": ta_data.get("macd_histogram", 0),
                    "volume_ratio": ta_data.get("volume_ratio", 1),
                    "adx": ta_data.get("adx", 0),
                    "change_1d": ta_data.get("change_1d", 0),
                    "change_5d": ta_data.get("change_5d", 0),
                    "change_20d": ta_data.get("change_20d", 0),
                    "atr_pct": ta_data.get("atr_pct", 0),
                    "ema_20": ta_data.get("ema_20", 0),
                    "ema_50": ta_data.get("ema_50", 0),
                    "is_breakout": ta_data.get("is_breakout", False),
                }

                opportunities.append(opportunity)

            except Exception as e:
                logger.error(f"Error analyzing {symbol}: {e}")
                continue

        # Sort by AI score (descending)
        opportunities.sort(key=lambda x: x["ai_score"], reverse=True)

        # Diversify: Don't have more than 2 stocks from same sector
        diversified = []
        sector_count: dict[str, int] = {}
        for opp in opportunities:
            sector = opp["sector"]
            if sector_count.get(sector, 0) < 2:
                diversified.append(opp)
                sector_count[sector] = sector_count.get(sector, 0) + 1
            if len(diversified) >= limit:
                break

        # Cache results
        self.last_scan_results = diversified
        self.last_scan_time = datetime.now()

        logger.info(f"Scan complete. Found {len(diversified)} top opportunities.")
        return diversified

    async def get_stock_analysis(self, symbol: str) -> Optional[dict]:
        """Get detailed analysis for a single stock."""
        df = await data_provider.fetch_ohlcv(symbol, period="1y")
        if df is None:
            return None

        ta_data = technical_analyzer.analyze(df)
        if not ta_data:
            return None

        if self._nifty_data is None:
            await self.detect_market_regime()

        ai_result = ai_scorer.score_opportunity(
            technical_data=ta_data,
            nifty_data=self._nifty_data,
            market_regime=self._market_regime,
        )

        return {
            "symbol": symbol,
            "technical": ta_data,
            "ai": ai_result,
            "regime": self._market_regime,
        }

    async def get_sector_strength(self) -> list[dict]:
        """Analyze relative strength of all sectors."""
        sectors_data = {}

        # Get a representative stock from each sector
        sector_symbols = {}
        for symbol, sector in __import__("app.data.universe", fromlist=["SECTOR_MAP"]).SECTOR_MAP.items():
            if sector not in sector_symbols:
                sector_symbols[sector] = []
            if len(sector_symbols[sector]) < 3:
                sector_symbols[sector].append(symbol)

        for sector, symbols in sector_symbols.items():
            changes = []
            for sym in symbols:
                df = await data_provider.fetch_ohlcv(sym, period="1mo")
                if df is not None and len(df) > 5:
                    change = ((df["close"].iloc[-1] / df["close"].iloc[0]) - 1) * 100
                    changes.append(float(change))

            if changes:
                avg_change = np.mean(changes)
                sectors_data[sector] = {
                    "sector": sector,
                    "avg_change_1m": round(avg_change, 2),
                    "num_stocks": len(changes),
                    "strength": "Strong" if avg_change > 3 else "Weak" if avg_change < -3 else "Neutral",
                }

        # Sort by performance
        result = sorted(
            sectors_data.values(),
            key=lambda x: x["avg_change_1m"],
            reverse=True,
        )
        return result


# Singleton
market_scanner = MarketScanner()
