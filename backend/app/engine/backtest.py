"""Backtesting Engine — Test strategies against historical data."""

import numpy as np
import pandas as pd
from datetime import datetime
from typing import Optional
import logging
import json

from app.engine.technical import technical_analyzer
from app.engine.ai_scorer import ai_scorer
from app.data.providers import data_provider

logger = logging.getLogger(__name__)


class BacktestEngine:
    """Vector-based backtesting engine for swing trading strategies."""

    def __init__(self):
        self.initial_capital = 300000.0

    async def run_backtest(
        self,
        symbol: str,
        strategy: str = "swing_momentum",
        period: str = "2y",
        initial_capital: float = 300000.0,
        risk_per_trade: float = 0.02,
    ) -> dict:
        """Run backtest for a given symbol and strategy.
        
        Returns performance metrics and trade list.
        """
        self.initial_capital = initial_capital
        
        # Fetch historical data
        df = await data_provider.fetch_ohlcv(symbol, period=period)
        if df is None or len(df) < 60:
            return {"error": f"Insufficient data for {symbol}"}

        # Run the strategy
        if strategy == "swing_momentum":
            result = self._backtest_swing_momentum(df, initial_capital, risk_per_trade)
        elif strategy == "breakout":
            result = self._backtest_breakout(df, initial_capital, risk_per_trade)
        elif strategy == "mean_reversion":
            result = self._backtest_mean_reversion(df, initial_capital, risk_per_trade)
        else:
            result = self._backtest_swing_momentum(df, initial_capital, risk_per_trade)

        result["symbol"] = symbol
        result["strategy"] = strategy
        result["period"] = period

        return result

    def _backtest_swing_momentum(
        self,
        df: pd.DataFrame,
        capital: float,
        risk_pct: float,
    ) -> dict:
        """Swing momentum strategy backtest.
        
        Entry: Price > EMA20 > EMA50, RSI 55-70, MACD bullish, Volume > 1.5x avg
        Exit: Price < EMA20 or RSI > 75 or stop loss hit (2x ATR)
        """
        close = df["close"]
        high = df["high"]
        low = df["low"]
        volume = df["volume"]

        # Compute indicators
        ema_20 = technical_analyzer.ema(close, 20)
        ema_50 = technical_analyzer.ema(close, 50)
        rsi = technical_analyzer.rsi(close, 14)
        macd_line, macd_signal, macd_hist = technical_analyzer.macd(close)
        atr = technical_analyzer.atr(high, low, close, 14)
        vol_sma = volume.rolling(20).mean()
        vol_ratio = volume / vol_sma

        # Signals
        trades = []
        equity_curve = [capital]
        current_capital = capital
        position = None

        for i in range(50, len(df)):
            price = float(close.iloc[i])
            date = df.index[i]

            if position is None:
                # Check entry conditions
                cond_ema = float(close.iloc[i]) > float(ema_20.iloc[i]) > float(ema_50.iloc[i])
                cond_rsi = 50 <= float(rsi.iloc[i]) <= 72
                cond_macd = float(macd_hist.iloc[i]) > 0
                cond_vol = float(vol_ratio.iloc[i]) > 1.2

                if cond_ema and cond_rsi and cond_macd and cond_vol:
                    current_atr = float(atr.iloc[i])
                    stop_loss = price - (current_atr * 2)
                    risk_per_share = price - stop_loss
                    risk_amount = current_capital * risk_pct
                    qty = max(1, int(risk_amount / risk_per_share))
                    invest_amount = qty * price

                    if invest_amount <= current_capital * 0.25:
                        position = {
                            "entry_date": date,
                            "entry_price": price,
                            "stop_loss": stop_loss,
                            "target": price + (risk_per_share * 2.5),
                            "quantity": qty,
                            "invested": invest_amount,
                            "max_price": price,
                        }
            else:
                # Update max price (for trailing stop)
                position["max_price"] = max(position["max_price"], price)
                trailing_stop = position["max_price"] - (float(atr.iloc[i]) * 1.5)
                effective_stop = max(position["stop_loss"], trailing_stop)

                # Check exit conditions
                exit_reason = None
                if price <= effective_stop:
                    exit_reason = "stop_loss"
                elif price >= position["target"]:
                    exit_reason = "target_hit"
                elif float(close.iloc[i]) < float(ema_20.iloc[i]):
                    exit_reason = "ema_break"
                elif float(rsi.iloc[i]) > 78:
                    exit_reason = "overbought"
                elif (date - position["entry_date"]).days > 30:
                    exit_reason = "max_holding"

                if exit_reason:
                    pnl = (price - position["entry_price"]) * position["quantity"]
                    pnl_pct = ((price / position["entry_price"]) - 1) * 100
                    current_capital += pnl

                    trades.append({
                        "entry_date": position["entry_date"].strftime("%Y-%m-%d"),
                        "exit_date": date.strftime("%Y-%m-%d"),
                        "entry_price": round(position["entry_price"], 2),
                        "exit_price": round(price, 2),
                        "quantity": position["quantity"],
                        "pnl": round(pnl, 2),
                        "pnl_pct": round(pnl_pct, 2),
                        "exit_reason": exit_reason,
                        "holding_days": (date - position["entry_date"]).days,
                    })
                    position = None

            equity_curve.append(current_capital)

        # Close any remaining position
        if position:
            price = float(close.iloc[-1])
            pnl = (price - position["entry_price"]) * position["quantity"]
            current_capital += pnl
            trades.append({
                "entry_date": position["entry_date"].strftime("%Y-%m-%d"),
                "exit_date": df.index[-1].strftime("%Y-%m-%d"),
                "entry_price": round(position["entry_price"], 2),
                "exit_price": round(price, 2),
                "quantity": position["quantity"],
                "pnl": round(pnl, 2),
                "pnl_pct": round(((price / position["entry_price"]) - 1) * 100, 2),
                "exit_reason": "end_of_period",
                "holding_days": (df.index[-1] - position["entry_date"]).days,
            })

        return self._compute_metrics(trades, equity_curve, capital, df)

    def _backtest_breakout(self, df, capital, risk_pct):
        """Breakout strategy: Buy on 20-day high breakout with volume confirmation."""
        close = df["close"]
        high = df["high"]
        low = df["low"]
        volume = df["volume"]

        atr = technical_analyzer.atr(high, low, close, 14)
        vol_sma = volume.rolling(20).mean()

        trades = []
        equity_curve = [capital]
        current_capital = capital
        position = None

        for i in range(25, len(df)):
            price = float(close.iloc[i])
            date = df.index[i]

            if position is None:
                high_20 = float(high.iloc[i-20:i].max())
                vol_ratio = float(volume.iloc[i] / vol_sma.iloc[i]) if vol_sma.iloc[i] > 0 else 1

                if price > high_20 and vol_ratio > 1.5:
                    current_atr = float(atr.iloc[i])
                    stop_loss = price - (current_atr * 2.5)
                    risk_per_share = price - stop_loss
                    risk_amount = current_capital * risk_pct
                    qty = max(1, int(risk_amount / risk_per_share))

                    if qty * price <= current_capital * 0.25:
                        position = {
                            "entry_date": date,
                            "entry_price": price,
                            "stop_loss": stop_loss,
                            "target": price + (risk_per_share * 3),
                            "quantity": qty,
                            "max_price": price,
                        }
            else:
                position["max_price"] = max(position["max_price"], price)
                trailing = position["max_price"] - float(atr.iloc[i]) * 2
                eff_stop = max(position["stop_loss"], trailing)

                exit_reason = None
                if price <= eff_stop:
                    exit_reason = "stop_loss"
                elif price >= position["target"]:
                    exit_reason = "target_hit"
                elif (date - position["entry_date"]).days > 25:
                    exit_reason = "max_holding"

                if exit_reason:
                    pnl = (price - position["entry_price"]) * position["quantity"]
                    current_capital += pnl
                    trades.append({
                        "entry_date": position["entry_date"].strftime("%Y-%m-%d"),
                        "exit_date": date.strftime("%Y-%m-%d"),
                        "entry_price": round(position["entry_price"], 2),
                        "exit_price": round(price, 2),
                        "quantity": position["quantity"],
                        "pnl": round(pnl, 2),
                        "pnl_pct": round(((price / position["entry_price"]) - 1) * 100, 2),
                        "exit_reason": exit_reason,
                        "holding_days": (date - position["entry_date"]).days,
                    })
                    position = None

            equity_curve.append(current_capital)

        return self._compute_metrics(trades, equity_curve, capital, df)

    def _backtest_mean_reversion(self, df, capital, risk_pct):
        """Mean reversion: Buy on RSI < 30 when above 200 SMA, sell on RSI > 65."""
        close = df["close"]
        high = df["high"]
        low = df["low"]

        rsi = technical_analyzer.rsi(close, 14)
        sma_200 = technical_analyzer.sma(close, 200)
        atr = technical_analyzer.atr(high, low, close, 14)

        trades = []
        equity_curve = [capital]
        current_capital = capital
        position = None

        for i in range(200, len(df)):
            price = float(close.iloc[i])
            date = df.index[i]

            if position is None:
                if float(rsi.iloc[i]) < 30 and price > float(sma_200.iloc[i]):
                    current_atr = float(atr.iloc[i])
                    stop_loss = price - (current_atr * 2)
                    risk_per_share = price - stop_loss
                    risk_amount = current_capital * risk_pct
                    qty = max(1, int(risk_amount / risk_per_share))

                    if qty * price <= current_capital * 0.25:
                        position = {
                            "entry_date": date,
                            "entry_price": price,
                            "stop_loss": stop_loss,
                            "quantity": qty,
                        }
            else:
                exit_reason = None
                if price <= position["stop_loss"]:
                    exit_reason = "stop_loss"
                elif float(rsi.iloc[i]) > 65:
                    exit_reason = "rsi_target"
                elif (date - position["entry_date"]).days > 20:
                    exit_reason = "max_holding"

                if exit_reason:
                    pnl = (price - position["entry_price"]) * position["quantity"]
                    current_capital += pnl
                    trades.append({
                        "entry_date": position["entry_date"].strftime("%Y-%m-%d"),
                        "exit_date": date.strftime("%Y-%m-%d"),
                        "entry_price": round(position["entry_price"], 2),
                        "exit_price": round(price, 2),
                        "quantity": position["quantity"],
                        "pnl": round(pnl, 2),
                        "pnl_pct": round(((price / position["entry_price"]) - 1) * 100, 2),
                        "exit_reason": exit_reason,
                        "holding_days": (date - position["entry_date"]).days,
                    })
                    position = None

            equity_curve.append(current_capital)

        return self._compute_metrics(trades, equity_curve, capital, df)

    def _compute_metrics(
        self,
        trades: list[dict],
        equity_curve: list[float],
        initial_capital: float,
        df: pd.DataFrame,
    ) -> dict:
        """Compute backtest performance metrics."""
        if not trades:
            return {
                "total_return": 0,
                "total_return_pct": 0,
                "max_drawdown": 0,
                "max_drawdown_pct": 0,
                "win_rate": 0,
                "total_trades": 0,
                "trades": [],
                "equity_curve": [],
            }

        final_capital = equity_curve[-1]
        total_return = final_capital - initial_capital
        total_return_pct = (total_return / initial_capital) * 100

        # Max drawdown
        peak = equity_curve[0]
        max_dd = 0
        for val in equity_curve:
            if val > peak:
                peak = val
            dd = (peak - val) / peak * 100
            max_dd = max(max_dd, dd)

        # Win/loss stats
        wins = [t for t in trades if t["pnl"] > 0]
        losses = [t for t in trades if t["pnl"] <= 0]
        win_rate = (len(wins) / len(trades)) * 100 if trades else 0

        avg_win = np.mean([t["pnl"] for t in wins]) if wins else 0
        avg_loss = np.mean([abs(t["pnl"]) for t in losses]) if losses else 1
        profit_factor = (sum(t["pnl"] for t in wins) / abs(sum(t["pnl"] for t in losses))) if losses and sum(t["pnl"] for t in losses) != 0 else 0

        avg_holding = np.mean([t["holding_days"] for t in trades]) if trades else 0

        # Sharpe ratio (annualized, approximate)
        if len(equity_curve) > 1:
            returns = pd.Series(equity_curve).pct_change().dropna()
            sharpe = (returns.mean() / returns.std()) * np.sqrt(252) if returns.std() > 0 else 0
        else:
            sharpe = 0

        # CAGR
        days = (df.index[-1] - df.index[0]).days
        years = days / 365.25
        if years > 0 and final_capital > 0:
            cagr = ((final_capital / initial_capital) ** (1 / years) - 1) * 100
        else:
            cagr = 0

        # Downsample equity curve for charting
        step = max(1, len(equity_curve) // 200)
        sampled_curve = [
            {"index": i, "value": round(equity_curve[i], 2)}
            for i in range(0, len(equity_curve), step)
        ]

        return {
            "total_return": round(total_return, 2),
            "total_return_pct": round(total_return_pct, 2),
            "cagr": round(cagr, 2),
            "sharpe_ratio": round(float(sharpe), 2),
            "max_drawdown": round(max_dd, 2),
            "max_drawdown_pct": round(max_dd, 2),
            "win_rate": round(win_rate, 1),
            "profit_factor": round(profit_factor, 2),
            "total_trades": len(trades),
            "winning_trades": len(wins),
            "losing_trades": len(losses),
            "avg_win": round(float(avg_win), 2),
            "avg_loss": round(float(avg_loss), 2),
            "avg_holding_days": round(float(avg_holding), 1),
            "final_capital": round(final_capital, 2),
            "trades": trades[-50:],  # Last 50 trades for display
            "equity_curve": sampled_curve,
            "start_date": df.index[0].strftime("%Y-%m-%d"),
            "end_date": df.index[-1].strftime("%Y-%m-%d"),
        }


# Singleton
backtest_engine = BacktestEngine()
