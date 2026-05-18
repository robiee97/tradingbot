# 🚀 SwingAI — AI-Powered NSE Swing Trading Platform

> Production-grade AI swing trading platform for the Indian NSE stock market.
> Scans 150+ F&O stocks, generates Top 5 high-probability trades using advanced technical analysis, AI scoring, and risk management.

⚠️ **Disclaimer**: This platform is for **educational and analytical purposes only**. It does not constitute financial advice. All trades execute in **paper trading mode** by default. Trading involves substantial risk of loss.

---

## Features

- **AI Trading Engine**: Hybrid scoring combining momentum, breakout, volume, relative strength, and regime analysis
- **Market Scanner**: Scans 80+ NSE F&O stocks in under 2 minutes
- **Risk Management**: ATR-based stops, position sizing, portfolio heat tracking, sector limits
- **11 Dashboard Pages**: Market overview, opportunities, portfolio, trades, AI predictions, backtesting, risk analytics, sectors, options, settings
- **Backtesting**: 3 strategies (swing momentum, breakout, mean reversion) with full metrics
- **Paper Trading**: Execute trades with ₹3,00,000 simulated capital
- **Dark/Light Theme**: Premium glassmorphism UI
- **Market Regime Detection**: Bullish/Bearish/Sideways/Volatile classification

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm

### 1. Start Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment config
cp .env.example .env

# Start server
uvicorn app.main:app --reload --port 8000
```

### 2. Start Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

### 3. Open Dashboard

Navigate to **http://localhost:3000**

---

## Architecture

```
┌─────────────────────────────────────────────────┐
│              Frontend (Next.js)                  │
│  ┌──────────┐ ┌──────────┐ ┌──────────────────┐│
│  │ Dashboard │ │  Charts  │ │  WebSocket Client││
│  └──────────┘ └──────────┘ └──────────────────┘│
└────────────────────┬────────────────────────────┘
                     │ REST API + WebSocket
┌────────────────────▼────────────────────────────┐
│              Backend (FastAPI)                    │
│  ┌──────────┐ ┌──────────┐ ┌──────────────────┐│
│  │ API Layer│ │ Scheduler│ │  WebSocket Server ││
│  └────┬─────┘ └────┬─────┘ └──────────────────┘│
│       │             │                            │
│  ┌────▼─────────────▼────────────────────────┐  │
│  │           Trading Engine                   │  │
│  │  ┌─────────┐ ┌────────┐ ┌──────────────┐ │  │
│  │  │ Scanner │ │   TA   │ │  AI Scorer   │ │  │
│  │  └─────────┘ └────────┘ └──────────────┘ │  │
│  │  ┌─────────┐ ┌────────┐ ┌──────────────┐ │  │
│  │  │  Risk   │ │Signals │ │  Backtest    │ │  │
│  │  └─────────┘ └────────┘ └──────────────┘ │  │
│  └───────────────────────────────────────────┘  │
│                                                  │
│  ┌──────────────────────────────────────────┐   │
│  │     Data Layer (yfinance + SQLite)       │   │
│  └──────────────────────────────────────────┘   │
└──────────────────────────────────────────────────┘
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/trades/top5` | Get top 5 signals |
| POST | `/api/trades/scan` | Run fresh market scan |
| POST | `/api/trades/execute/{id}` | Execute paper trade |
| GET | `/api/trades/positions` | Open positions |
| GET | `/api/trades/closed` | Trade journal |
| POST | `/api/trades/close/{id}` | Close position |
| GET | `/api/portfolio` | Portfolio state |
| GET | `/api/portfolio/pnl` | P&L breakdown |
| GET | `/api/portfolio/analytics` | Risk analytics |
| GET | `/api/market/overview` | Market + regime |
| GET | `/api/market/chart/{symbol}` | OHLCV data |
| GET | `/api/market/sectors` | Sector strength |
| POST | `/api/backtest/run` | Run backtest |
| WS | `/ws` | Real-time updates |

---

## Trading Logic

### Entry Conditions (BUY Signal)
1. ✅ NIFTY 50 in bullish/neutral regime
2. ✅ Price above 20 EMA AND 50 EMA
3. ✅ RSI between 55–70 (momentum sweet spot)
4. ✅ MACD bullish crossover (histogram > 0)
5. ✅ Volume > 1.2x 20-day average
6. ✅ ADX > 20 (trending market)

### Risk Rules
- Max 2% capital risk per trade
- ATR-based stop loss (2x ATR below entry)
- Trailing stop after 1x ATR profit
- Max 6% total portfolio heat
- Max 30% sector concentration
- Max 10 simultaneous positions

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Next.js 15, TailwindCSS, Zustand, Lucide Icons |
| Charts | TradingView Lightweight Charts |
| Backend | Python FastAPI, SQLAlchemy |
| Database | SQLite (dev) → PostgreSQL (prod) |
| AI/ML | NumPy, pandas, scikit-learn ready |
| Data | yfinance (NSE EOD data) |
| Deployment | Docker Compose |

---

## License

MIT License. For educational purposes only.
