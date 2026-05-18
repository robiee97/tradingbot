"""Market data API endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.database import get_db
from app.data.providers import data_provider
from app.data.universe import NSE_FNO_STOCKS, NSE_ETFS, INDICES, get_sector
from app.engine.scanner import market_scanner
from app.engine.technical import technical_analyzer
from app.models.market import MarketRegime

router = APIRouter(prefix="/api/market", tags=["market"])


@router.get("/overview")
async def get_market_overview(db: AsyncSession = Depends(get_db)):
    """Get market overview with indices, regime, and breadth."""
    regime = await market_scanner.detect_market_regime()

    # Fetch key indices
    indices_data = {}
    for key in ["NIFTY50", "BANKNIFTY", "NIFTYIT"]:
        df = await data_provider.fetch_index_data(key, period="1mo")
        if df is not None and len(df) > 1:
            current = float(df["close"].iloc[-1])
            prev = float(df["close"].iloc[-2])
            change = current - prev
            change_pct = (change / prev) * 100

            indices_data[key] = {
                "name": key,
                "price": round(current, 2),
                "change": round(change, 2),
                "change_pct": round(change_pct, 2),
            }

    # Store regime in DB
    regime_record = MarketRegime(
        regime=regime["regime"],
        nifty_trend=regime["nifty_trend"],
        nifty_price=regime["nifty_price"],
        nifty_change_pct=regime["nifty_change_pct"],
        india_vix=regime["india_vix"],
        breadth_pct=regime.get("breadth_pct", 50),
    )
    db.add(regime_record)
    await db.commit()

    return {
        "regime": regime,
        "indices": indices_data,
        "total_fno_stocks": len(NSE_FNO_STOCKS),
        "total_etfs": len(NSE_ETFS),
    }


@router.get("/chart/{symbol}")
async def get_chart_data(symbol: str, period: str = "6mo"):
    """Get OHLCV chart data for a symbol."""
    df = await data_provider.fetch_ohlcv(symbol, period=period)
    if df is None:
        return {"error": f"No data for {symbol}", "data": []}

    data = []
    for idx, row in df.iterrows():
        data.append({
            "time": idx.strftime("%Y-%m-%d"),
            "open": round(float(row["open"]), 2),
            "high": round(float(row["high"]), 2),
            "low": round(float(row["low"]), 2),
            "close": round(float(row["close"]), 2),
            "volume": int(row["volume"]),
        })

    # Also compute key indicators for overlay
    ta = technical_analyzer.analyze(df)

    return {
        "symbol": symbol,
        "sector": get_sector(symbol),
        "data": data,
        "indicators": {
            "ema_20": ta.get("ema_20"),
            "ema_50": ta.get("ema_50"),
            "rsi": ta.get("rsi"),
            "macd": ta.get("macd"),
            "atr": ta.get("atr"),
        } if ta else {},
    }


@router.get("/regime")
async def get_market_regime(db: AsyncSession = Depends(get_db)):
    """Get current and historical market regimes."""
    result = await db.execute(
        select(MarketRegime)
        .order_by(desc(MarketRegime.detected_at))
        .limit(30)
    )
    regimes = result.scalars().all()

    if not regimes:
        regime = await market_scanner.detect_market_regime()
        return {"current": regime, "history": []}

    return {
        "current": {
            "regime": regimes[0].regime,
            "nifty_trend": regimes[0].nifty_trend,
            "nifty_price": regimes[0].nifty_price,
            "india_vix": regimes[0].india_vix,
            "detected_at": regimes[0].detected_at.isoformat(),
        },
        "history": [
            {
                "regime": r.regime,
                "nifty_price": r.nifty_price,
                "india_vix": r.india_vix,
                "detected_at": r.detected_at.isoformat(),
            }
            for r in regimes
        ],
    }


@router.get("/sectors")
async def get_sector_strength():
    """Get sector strength analysis."""
    sectors = await market_scanner.get_sector_strength()
    return {"sectors": sectors}


@router.get("/analysis/{symbol}")
async def get_stock_analysis(symbol: str):
    """Get detailed analysis for a single stock."""
    analysis = await market_scanner.get_stock_analysis(symbol)
    if analysis is None:
        return {"error": f"Could not analyze {symbol}"}
    return analysis
