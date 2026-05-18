"""Application configuration."""

import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """App settings loaded from environment variables."""

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/trading.db"

    # Trading
    initial_capital: float = 300000.0
    max_risk_per_trade: float = 0.02
    max_sector_exposure: float = 0.30
    max_portfolio_heat: float = 0.06  # Max 6% total portfolio risk
    trading_mode: str = "paper"  # paper or live

    # Broker APIs
    zerodha_api_key: Optional[str] = None
    zerodha_api_secret: Optional[str] = None
    angel_one_api_key: Optional[str] = None
    angel_one_client_id: Optional[str] = None

    # Notifications
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None

    # App
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    frontend_url: str = "http://localhost:3000"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }


settings = Settings()
