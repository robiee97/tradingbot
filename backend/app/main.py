"""FastAPI main application — AI Swing Trading Platform for NSE."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.config import settings
from app.api import trades, portfolio, market, backtest, websocket

# Import all models so Base.metadata.create_all() creates their tables
import app.models.trade       # noqa: F401
import app.models.portfolio   # noqa: F401
import app.models.market      # noqa: F401

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    # Startup
    logger.info("🚀 Starting AI Swing Trading Platform...")
    await init_db()
    logger.info("✅ Database initialized")
    logger.info(f"💰 Initial capital: ₹{settings.initial_capital:,.0f}")
    logger.info(f"📊 Trading mode: {settings.trading_mode}")
    yield
    # Shutdown
    logger.info("👋 Shutting down trading platform...")


app = FastAPI(
    title="AI Swing Trading Platform — NSE",
    description=(
        "Production-grade AI-powered swing trading platform for the Indian NSE stock market. "
        "Generates Top 5 high-probability swing trades using advanced quantitative, technical, "
        "sentiment, and risk models. ⚠️ For educational purposes only. Not financial advice."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(trades.router)
app.include_router(portfolio.router)
app.include_router(market.router)
app.include_router(backtest.router)
app.include_router(websocket.router)


@app.get("/")
async def root():
    return {
        "name": "AI Swing Trading Platform — NSE India",
        "version": "1.0.0",
        "status": "running",
        "trading_mode": settings.trading_mode,
        "initial_capital": settings.initial_capital,
        "disclaimer": "This platform is for educational purposes only. Not financial advice.",
    }


@app.get("/api/health")
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.app_host, port=settings.app_port, reload=True)
