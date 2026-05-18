"""NSE-specific data utilities."""

from typing import Optional
import logging

logger = logging.getLogger(__name__)

# NIFTY 50 constituent weights (approximate, top 30)
NIFTY50_WEIGHTS = {
    "HDFCBANK": 13.2, "RELIANCE": 10.1, "ICICIBANK": 8.0,
    "INFY": 6.5, "TCS": 4.2, "BHARTIARTL": 3.8,
    "ITC": 3.6, "LT": 3.5, "SBIN": 3.3,
    "KOTAKBANK": 2.8, "AXISBANK": 2.7, "HINDUNILVR": 2.5,
    "BAJFINANCE": 2.3, "MARUTI": 1.8, "SUNPHARMA": 1.7,
    "TITAN": 1.6, "NTPC": 1.5, "TATAMOTORS": 1.4,
    "HCLTECH": 1.4, "M&M": 1.3, "POWERGRID": 1.2,
    "ADANIENT": 1.1, "ULTRACEMCO": 1.0, "ASIANPAINT": 1.0,
    "WIPRO": 0.9, "BAJAJFINSV": 0.9, "JSWSTEEL": 0.8,
    "TATASTEEL": 0.7, "ONGC": 0.7, "NESTLEIND": 0.6,
}


def is_fno_stock(symbol: str) -> bool:
    """Check if a stock is available in F&O segment."""
    from app.data.universe import NSE_FNO_STOCKS
    return symbol in NSE_FNO_STOCKS


def get_lot_size(symbol: str) -> int:
    """Get F&O lot size for a symbol (approximate/default values)."""
    # These are approximate and change quarterly
    LOT_SIZES = {
        "RELIANCE": 250, "TCS": 150, "HDFCBANK": 550,
        "INFY": 300, "ICICIBANK": 700, "SBIN": 750,
        "BAJFINANCE": 125, "AXISBANK": 600, "KOTAKBANK": 400,
        "ITC": 1600, "HINDUNILVR": 300, "LT": 150,
        "TATAMOTORS": 1100, "MARUTI": 50, "TITAN": 175,
        "SUNPHARMA": 350, "BHARTIARTL": 475, "WIPRO": 1500,
    }
    return LOT_SIZES.get(symbol, 500)  # Default lot size


def format_inr(amount: float) -> str:
    """Format amount in Indian Rupee format with commas."""
    if amount < 0:
        return f"-₹{abs(amount):,.2f}"
    return f"₹{amount:,.2f}"
