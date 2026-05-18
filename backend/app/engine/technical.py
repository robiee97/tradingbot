"""Technical analysis engine — computes all indicators for swing trading."""

import pandas as pd
import numpy as np
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class TechnicalAnalyzer:
    """Computes technical indicators for swing trading analysis."""

    # ─── Moving Averages ───────────────────────────────────────────────

    @staticmethod
    def ema(series: pd.Series, period: int) -> pd.Series:
        return series.ewm(span=period, adjust=False).mean()

    @staticmethod
    def sma(series: pd.Series, period: int) -> pd.Series:
        return series.rolling(window=period).mean()

    # ─── RSI ───────────────────────────────────────────────────────────

    @staticmethod
    def rsi(close: pd.Series, period: int = 14) -> pd.Series:
        delta = close.diff()
        gain = delta.where(delta > 0, 0.0)
        loss = -delta.where(delta < 0, 0.0)
        avg_gain = gain.ewm(alpha=1/period, min_periods=period).mean()
        avg_loss = loss.ewm(alpha=1/period, min_periods=period).mean()
        rs = avg_gain / avg_loss.replace(0, np.nan)
        return 100 - (100 / (1 + rs))

    # ─── MACD ──────────────────────────────────────────────────────────

    @staticmethod
    def macd(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
        ema_fast = close.ewm(span=fast, adjust=False).mean()
        ema_slow = close.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram

    # ─── ATR (Average True Range) ─────────────────────────────────────

    @staticmethod
    def atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        prev_close = close.shift(1)
        tr1 = high - low
        tr2 = (high - prev_close).abs()
        tr3 = (low - prev_close).abs()
        true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        return true_range.ewm(span=period, adjust=False).mean()

    # ─── Bollinger Bands ───────────────────────────────────────────────

    @staticmethod
    def bollinger_bands(close: pd.Series, period: int = 20, std_dev: float = 2.0):
        mid = close.rolling(window=period).mean()
        std = close.rolling(window=period).std()
        upper = mid + (std * std_dev)
        lower = mid - (std * std_dev)
        bandwidth = ((upper - lower) / mid) * 100
        return upper, mid, lower, bandwidth

    # ─── Stochastic ────────────────────────────────────────────────────

    @staticmethod
    def stochastic(high: pd.Series, low: pd.Series, close: pd.Series,
                   k_period: int = 14, d_period: int = 3):
        lowest_low = low.rolling(window=k_period).min()
        highest_high = high.rolling(window=k_period).max()
        k = 100 * (close - lowest_low) / (highest_high - lowest_low).replace(0, np.nan)
        d = k.rolling(window=d_period).mean()
        return k, d

    # ─── Volume Analysis ──────────────────────────────────────────────

    @staticmethod
    def volume_sma_ratio(volume: pd.Series, period: int = 20) -> pd.Series:
        vol_sma = volume.rolling(window=period).mean()
        return volume / vol_sma.replace(0, np.nan)

    @staticmethod
    def obv(close: pd.Series, volume: pd.Series) -> pd.Series:
        direction = np.sign(close.diff())
        return (direction * volume).cumsum()

    @staticmethod
    def vwap_approx(high: pd.Series, low: pd.Series, close: pd.Series,
                    volume: pd.Series) -> pd.Series:
        """Approximate VWAP using typical price * volume."""
        typical_price = (high + low + close) / 3
        cum_tp_vol = (typical_price * volume).cumsum()
        cum_vol = volume.cumsum()
        return cum_tp_vol / cum_vol.replace(0, np.nan)

    # ─── Support & Resistance ──────────────────────────────────────────

    @staticmethod
    def support_resistance(high: pd.Series, low: pd.Series, close: pd.Series,
                          lookback: int = 20):
        """Detect simple support and resistance levels using pivot points."""
        recent_high = high.rolling(window=lookback).max()
        recent_low = low.rolling(window=lookback).min()

        # Fibonacci-style levels
        price_range = recent_high - recent_low
        r1 = recent_low.iloc[-1] + price_range.iloc[-1] * 0.618
        r2 = recent_low.iloc[-1] + price_range.iloc[-1] * 0.786
        s1 = recent_high.iloc[-1] - price_range.iloc[-1] * 0.618
        s2 = recent_high.iloc[-1] - price_range.iloc[-1] * 0.786

        return {
            "resistance_1": float(r1),
            "resistance_2": float(recent_high.iloc[-1]),
            "support_1": float(s1),
            "support_2": float(recent_low.iloc[-1]),
        }

    # ─── ADX (Average Directional Index) ──────────────────────────────

    @staticmethod
    def adx(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        plus_dm = high.diff()
        minus_dm = -low.diff()

        plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0.0)
        minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0.0)

        prev_close = close.shift(1)
        tr = pd.concat([
            high - low,
            (high - prev_close).abs(),
            (low - prev_close).abs()
        ], axis=1).max(axis=1)

        atr_val = tr.ewm(span=period, adjust=False).mean()
        plus_di = 100 * plus_dm.ewm(span=period, adjust=False).mean() / atr_val.replace(0, np.nan)
        minus_di = 100 * minus_dm.ewm(span=period, adjust=False).mean() / atr_val.replace(0, np.nan)

        dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan)
        adx_val = dx.ewm(span=period, adjust=False).mean()
        return adx_val

    # ─── Comprehensive Analysis ───────────────────────────────────────

    def analyze(self, df: pd.DataFrame) -> dict:
        """Run full technical analysis on OHLCV DataFrame.
        
        Returns a dict with all computed indicators and scores.
        """
        if df is None or len(df) < 50:
            return {}

        close = df["close"]
        high = df["high"]
        low = df["low"]
        volume = df["volume"]
        current_price = float(close.iloc[-1])

        try:
            # Moving Averages
            ema_9 = self.ema(close, 9)
            ema_20 = self.ema(close, 20)
            ema_50 = self.ema(close, 50)
            sma_200 = self.sma(close, 200)

            # Momentum
            rsi_val = self.rsi(close, 14)
            macd_line, macd_signal, macd_hist = self.macd(close)
            stoch_k, stoch_d = self.stochastic(high, low, close)

            # Volatility
            atr_val = self.atr(high, low, close, 14)
            bb_upper, bb_mid, bb_lower, bb_bandwidth = self.bollinger_bands(close)

            # Volume
            vol_ratio = self.volume_sma_ratio(volume, 20)
            obv_val = self.obv(close, volume)

            # Trend
            adx_val = self.adx(high, low, close, 14)

            # Support/Resistance
            sr_levels = self.support_resistance(high, low, close)

            # ─── Scoring ──────────────────────────────────────────

            # Trend Score (0-100)
            trend_score = 50.0
            if current_price > float(ema_20.iloc[-1]):
                trend_score += 10
            if current_price > float(ema_50.iloc[-1]):
                trend_score += 10
            if len(sma_200.dropna()) > 0 and current_price > float(sma_200.dropna().iloc[-1]):
                trend_score += 10
            if float(ema_9.iloc[-1]) > float(ema_20.iloc[-1]):
                trend_score += 10
            if float(ema_20.iloc[-1]) > float(ema_50.iloc[-1]):
                trend_score += 10

            # Momentum Score (0-100)
            rsi_current = float(rsi_val.iloc[-1]) if not pd.isna(rsi_val.iloc[-1]) else 50
            momentum_score = 50.0
            if 55 <= rsi_current <= 70:
                momentum_score += 20  # Sweet spot
            elif 40 <= rsi_current <= 55:
                momentum_score += 10
            elif rsi_current > 70:
                momentum_score -= 10  # Overbought
            elif rsi_current < 30:
                momentum_score += 15  # Mean reversion opportunity

            macd_current = float(macd_line.iloc[-1]) if not pd.isna(macd_line.iloc[-1]) else 0
            macd_signal_current = float(macd_signal.iloc[-1]) if not pd.isna(macd_signal.iloc[-1]) else 0
            macd_hist_current = float(macd_hist.iloc[-1]) if not pd.isna(macd_hist.iloc[-1]) else 0

            if macd_current > macd_signal_current:
                momentum_score += 15  # Bullish crossover
            if macd_hist_current > 0 and macd_hist.iloc[-2] < 0 if len(macd_hist) > 1 else False:
                momentum_score += 15  # Fresh crossover

            # Volume Score (0-100)
            vol_ratio_current = float(vol_ratio.iloc[-1]) if not pd.isna(vol_ratio.iloc[-1]) else 1.0
            volume_score = 50.0
            if vol_ratio_current > 2.0:
                volume_score += 30  # Volume spike
            elif vol_ratio_current > 1.5:
                volume_score += 20
            elif vol_ratio_current > 1.2:
                volume_score += 10
            elif vol_ratio_current < 0.5:
                volume_score -= 20  # Low volume warning

            # OBV trend
            if len(obv_val.dropna()) >= 5:
                obv_trend = float(obv_val.iloc[-1] - obv_val.iloc[-5])
                if obv_trend > 0 and close.iloc[-1] > close.iloc[-5]:
                    volume_score += 10  # Volume confirms price
                elif obv_trend > 0 and close.iloc[-1] < close.iloc[-5]:
                    volume_score += 5  # Accumulation

            # Volatility metrics
            atr_current = float(atr_val.iloc[-1]) if not pd.isna(atr_val.iloc[-1]) else 0
            atr_pct = (atr_current / current_price) * 100 if current_price > 0 else 0

            # Breakout detection
            is_breakout = False
            high_20 = float(high.rolling(20).max().iloc[-2]) if len(high) > 20 else current_price
            if current_price > high_20 and vol_ratio_current > 1.3:
                is_breakout = True

            # ADX trend strength
            adx_current = float(adx_val.iloc[-1]) if not pd.isna(adx_val.iloc[-1]) else 0

            # Price change metrics
            change_1d = ((close.iloc[-1] / close.iloc[-2]) - 1) * 100 if len(close) > 1 else 0
            change_5d = ((close.iloc[-1] / close.iloc[-5]) - 1) * 100 if len(close) > 5 else 0
            change_20d = ((close.iloc[-1] / close.iloc[-20]) - 1) * 100 if len(close) > 20 else 0

            return {
                "current_price": current_price,
                # Moving Averages
                "ema_9": float(ema_9.iloc[-1]),
                "ema_20": float(ema_20.iloc[-1]),
                "ema_50": float(ema_50.iloc[-1]),
                "sma_200": float(sma_200.iloc[-1]) if not pd.isna(sma_200.iloc[-1]) else None,
                # Momentum
                "rsi": rsi_current,
                "macd": macd_current,
                "macd_signal": macd_signal_current,
                "macd_histogram": macd_hist_current,
                "stoch_k": float(stoch_k.iloc[-1]) if not pd.isna(stoch_k.iloc[-1]) else None,
                "stoch_d": float(stoch_d.iloc[-1]) if not pd.isna(stoch_d.iloc[-1]) else None,
                # Volatility
                "atr": atr_current,
                "atr_pct": atr_pct,
                "bb_upper": float(bb_upper.iloc[-1]) if not pd.isna(bb_upper.iloc[-1]) else None,
                "bb_lower": float(bb_lower.iloc[-1]) if not pd.isna(bb_lower.iloc[-1]) else None,
                "bb_bandwidth": float(bb_bandwidth.iloc[-1]) if not pd.isna(bb_bandwidth.iloc[-1]) else None,
                # Volume
                "volume_ratio": vol_ratio_current,
                "avg_volume": float(volume.rolling(20).mean().iloc[-1]) if not pd.isna(volume.rolling(20).mean().iloc[-1]) else 0,
                # Trend
                "adx": adx_current,
                "is_breakout": is_breakout,
                # Support/Resistance
                **sr_levels,
                # Scores
                "trend_score": min(max(trend_score, 0), 100),
                "momentum_score": min(max(momentum_score, 0), 100),
                "volume_score": min(max(volume_score, 0), 100),
                # Price changes
                "change_1d": float(change_1d),
                "change_5d": float(change_5d),
                "change_20d": float(change_20d),
            }
        except Exception as e:
            logger.error(f"Technical analysis error: {e}")
            return {}


# Singleton
technical_analyzer = TechnicalAnalyzer()
