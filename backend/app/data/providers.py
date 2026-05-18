"""Data provider abstraction — fetches market data from yfinance or broker APIs."""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional
import logging
import asyncio
from concurrent.futures import ThreadPoolExecutor

from app.data.universe import get_yfinance_symbol, INDICES

logger = logging.getLogger(__name__)
_executor = ThreadPoolExecutor(max_workers=4)


class MarketDataProvider:
    """Fetches OHLCV and market data. Uses yfinance as primary source."""

    def __init__(self):
        self._cache: dict[str, dict] = {}
        self._cache_expiry: dict[str, datetime] = {}
        self._cache_ttl = timedelta(minutes=30)

    def _is_cached(self, key: str) -> bool:
        if key in self._cache and key in self._cache_expiry:
            return datetime.now() < self._cache_expiry[key]
        return False

    def _set_cache(self, key: str, data):
        self._cache[key] = data
        self._cache_expiry[key] = datetime.now() + self._cache_ttl

    def _fetch_ohlcv_sync(
        self,
        symbol: str,
        period: str = "6mo",
        interval: str = "1d",
    ) -> Optional[pd.DataFrame]:
        """Synchronous fetch of OHLCV data."""
        try:
            yf_symbol = get_yfinance_symbol(symbol)
            ticker = yf.Ticker(yf_symbol)
            df = ticker.history(period=period, interval=interval)
            if df.empty:
                logger.warning(f"No data returned for {symbol}")
                return None
            df.index = pd.to_datetime(df.index)
            if df.index.tz is not None:
                df.index = df.index.tz_localize(None)
            # Standardize column names
            df = df.rename(columns={
                "Open": "open",
                "High": "high",
                "Low": "low",
                "Close": "close",
                "Volume": "volume",
            })
            df["symbol"] = symbol
            # Keep only needed columns
            cols = [c for c in ["open", "high", "low", "close", "volume", "symbol"] if c in df.columns]
            return df[cols]
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {e}")
            return None

    async def fetch_ohlcv(
        self,
        symbol: str,
        period: str = "6mo",
        interval: str = "1d",
    ) -> Optional[pd.DataFrame]:
        """Async fetch of OHLCV data."""
        cache_key = f"ohlcv_{symbol}_{period}_{interval}"
        if self._is_cached(cache_key):
            return self._cache[cache_key]

        loop = asyncio.get_event_loop()
        df = await loop.run_in_executor(
            _executor,
            self._fetch_ohlcv_sync,
            symbol,
            period,
            interval,
        )
        if df is not None:
            self._set_cache(cache_key, df)
        return df

    def _fetch_batch_sync(
        self,
        symbols: list[str],
        period: str = "6mo",
    ) -> dict[str, pd.DataFrame]:
        """Bulk download using yf.download() — much faster than individual fetches."""
        try:
            yf_symbols = [get_yfinance_symbol(s) for s in symbols]
            yf_symbol_str = " ".join(yf_symbols)

            logger.info(f"Bulk downloading {len(symbols)} symbols...")
            raw = yf.download(
                yf_symbol_str,
                period=period,
                group_by="ticker",
                progress=False,
                threads=True,
            )

            result = {}
            for i, symbol in enumerate(symbols):
                yf_sym = yf_symbols[i]
                try:
                    if len(symbols) == 1:
                        df = raw.copy()
                    else:
                        if yf_sym not in raw.columns.get_level_values(0):
                            continue
                        df = raw[yf_sym].copy()

                    df = df.dropna(subset=["Close"] if "Close" in df.columns else [])
                    if df.empty or len(df) < 10:
                        continue

                    df.index = pd.to_datetime(df.index)
                    if df.index.tz is not None:
                        df.index = df.index.tz_localize(None)

                    df = df.rename(columns={
                        "Open": "open", "High": "high",
                        "Low": "low", "Close": "close", "Volume": "volume",
                    })
                    cols = [c for c in ["open", "high", "low", "close", "volume"] if c in df.columns]
                    df = df[cols]
                    df["symbol"] = symbol
                    result[symbol] = df
                except Exception as e:
                    logger.debug(f"Skipping {symbol}: {e}")
                    continue

            logger.info(f"Bulk download: got data for {len(result)}/{len(symbols)} symbols")
            return result
        except Exception as e:
            logger.error(f"Bulk download failed: {e}")
            # Fallback: fetch individually
            return self._fetch_individual_fallback(symbols, period)

    def _fetch_individual_fallback(self, symbols: list[str], period: str) -> dict[str, pd.DataFrame]:
        """Fallback: fetch one by one if bulk fails."""
        result = {}
        for symbol in symbols:
            df = self._fetch_ohlcv_sync(symbol, period)
            if df is not None:
                result[symbol] = df
        return result

    async def fetch_batch_ohlcv(
        self,
        symbols: list[str],
        period: str = "6mo",
        interval: str = "1d",
    ) -> dict[str, pd.DataFrame]:
        """Fetch OHLCV data for multiple symbols using bulk download."""
        # Check cache first
        uncached = []
        cached_results = {}
        for s in symbols:
            cache_key = f"ohlcv_{s}_{period}_{interval}"
            if self._is_cached(cache_key):
                cached_results[s] = self._cache[cache_key]
            else:
                uncached.append(s)

        if not uncached:
            return cached_results

        # Bulk download uncached symbols
        loop = asyncio.get_event_loop()
        new_data = await loop.run_in_executor(
            _executor,
            self._fetch_batch_sync,
            uncached,
            period,
        )

        # Cache new results
        for symbol, df in new_data.items():
            cache_key = f"ohlcv_{symbol}_{period}_{interval}"
            self._set_cache(cache_key, df)

        # Merge
        cached_results.update(new_data)
        return cached_results

    async def fetch_index_data(
        self,
        index_key: str = "NIFTY50",
        period: str = "6mo",
    ) -> Optional[pd.DataFrame]:
        """Fetch index data (NIFTY 50, BANKNIFTY, etc.)."""
        if index_key not in INDICES:
            logger.error(f"Unknown index: {index_key}")
            return None

        yf_symbol = INDICES[index_key]
        cache_key = f"index_{index_key}_{period}"
        if self._is_cached(cache_key):
            return self._cache[cache_key]

        loop = asyncio.get_event_loop()

        def _fetch():
            try:
                ticker = yf.Ticker(yf_symbol)
                df = ticker.history(period=period)
                if not df.empty:
                    df.index = pd.to_datetime(df.index)
                    if df.index.tz is not None:
                        df.index = df.index.tz_localize(None)
                    df = df.rename(columns={
                        "Open": "open", "High": "high",
                        "Low": "low", "Close": "close", "Volume": "volume",
                    })
                    cols = [c for c in ["open", "high", "low", "close", "volume"] if c in df.columns]
                    return df[cols]
                return None
            except Exception as e:
                logger.error(f"Error fetching index {index_key}: {e}")
                return None

        df = await loop.run_in_executor(_executor, _fetch)
        if df is not None:
            self._set_cache(cache_key, df)
        return df

    async def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current/last closing price for a symbol."""
        df = await self.fetch_ohlcv(symbol, period="5d", interval="1d")
        if df is not None and not df.empty:
            return float(df["close"].iloc[-1])
        return None

    async def get_india_vix(self) -> Optional[float]:
        """Fetch current India VIX level."""
        try:
            loop = asyncio.get_event_loop()

            def _fetch():
                try:
                    ticker = yf.Ticker("^INDIAVIX")
                    df = ticker.history(period="5d")
                    if not df.empty:
                        return float(df["Close"].iloc[-1])
                    return None
                except Exception:
                    return None

            return await loop.run_in_executor(_executor, _fetch)
        except Exception as e:
            logger.error(f"Error fetching India VIX: {e}")
            return None

    def clear_cache(self):
        """Clear all cached data."""
        self._cache.clear()
        self._cache_expiry.clear()


# Singleton instance
data_provider = MarketDataProvider()
