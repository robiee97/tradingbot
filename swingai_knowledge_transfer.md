# SwingAI — Complete Knowledge Transfer

> AI-Powered NSE Swing Trading Platform • ₹3,00,000 Capital • Paper Trading

![Dashboard Screenshot](/Users/robinkumar/.gemini/antigravity/brain/96b9085a-2413-40c1-ad11-f5d07faa0c13/artifacts/dashboard_screenshot.png)

---

## 1. What Is SwingAI?

SwingAI is a **full-stack AI trading platform** that scans the Indian NSE stock market daily and generates the **Top 5 highest-probability swing trades** (3–30 day holds). It combines 14 technical indicators, a 7-component AI scoring engine, ATR-based risk management, and a premium glassmorphic dashboard.

| Attribute | Value |
|-----------|-------|
| **Market** | NSE India (Cash + F&O) |
| **Capital** | ₹3,00,000 INR |
| **Style** | Swing Trading (3–30 days) |
| **Risk** | Max 2% per trade, 6% total heat |
| **Mode** | Paper Trading (simulated) |
| **Universe** | 150+ F&O stocks, 15 ETFs, 10 indices |

---

## 2. High-Level Architecture

```mermaid
graph TB
    subgraph Frontend["Frontend — Next.js 15"]
        UI["11-Page Dashboard"]
        Store["Zustand State"]
        API_Client["API Client"]
    end

    subgraph Backend["Backend — FastAPI"]
        REST["REST API Layer"]
        WS["WebSocket Handler"]
        
        subgraph Engine["Trading Engine"]
            Scanner["Market Scanner"]
            TA["Technical Analyzer"]
            AI["AI Scorer"]
            Risk["Risk Manager"]
            Signals["Signal Generator"]
            BT["Backtest Engine"]
        end
        
        subgraph Data["Data Layer"]
            YF["yfinance 1.3"]
            Universe["NSE Universe"]
            DB["SQLite via SQLAlchemy"]
        end
    end

    UI --> API_Client
    API_Client -->|HTTP/WS| REST
    API_Client -->|WebSocket| WS
    REST --> Signals
    Signals --> Scanner
    Scanner --> TA
    Scanner --> AI
    Scanner --> Risk
    TA --> YF
    AI --> TA
    Signals --> DB
    BT --> TA
    BT --> YF
```

---

## 3. Complete Data Flow — "Scan Markets" Button

This is the **core flow** — what happens when a user clicks "Scan Markets":

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API as FastAPI
    participant SG as SignalGenerator
    participant MS as MarketScanner
    participant YF as yfinance
    participant TA as TechnicalAnalyzer
    participant AI as AIScorer
    participant RM as RiskManager
    participant DB as SQLite

    User->>Frontend: Click "Scan Markets"
    Frontend->>API: POST /api/trades/scan
    API->>SG: generate_signals(db, limit=5)
    SG->>DB: Get portfolio (available cash)
    SG->>MS: scan_stocks(limit=5, capital)
    
    Note over MS: Step 1: Market Regime
    MS->>YF: fetch NIFTY 50 (6mo)
    YF-->>MS: OHLCV DataFrame
    MS->>TA: analyze(nifty_df)
    TA-->>MS: regime = bullish/bearish/sideways/volatile

    Note over MS: Step 2: Bulk Download
    MS->>YF: yf.download(30 symbols, 6mo)
    YF-->>MS: Multi-ticker DataFrame

    Note over MS: Step 3: Analyze Each Stock
    loop For each of 30 stocks
        MS->>TA: analyze(stock_df)
        TA-->>MS: 14 indicators + 3 scores
        MS->>AI: score_opportunity(ta_data, nifty, regime)
        AI-->>MS: total_score (0-100) + direction
        alt Score >= 40 AND R:R >= 1.5
            MS->>RM: calculate_stop_loss(entry, atr)
            MS->>RM: calculate_targets(entry, stop)
            MS->>RM: calculate_position_size(capital, entry, stop)
            MS-->>MS: Add to opportunities[]
        end
    end

    MS->>MS: Sort by AI score, diversify sectors (max 2/sector)
    MS-->>SG: Top 5 opportunities

    SG->>DB: INSERT 5 TradeSignal rows
    SG-->>API: signals[]
    API-->>Frontend: JSON response
    Frontend->>User: Render 5 signal cards
```

---

## 4. Feature Breakdown by Page

### 📊 Page 1: Market Overview (`/`)
- NIFTY 50 price + trend + daily change
- India VIX level
- Market regime badge (Bullish/Bearish/Sideways/Volatile)
- Portfolio summary card (capital, P&L, positions)
- Last scan timestamp

### 🎯 Page 2: Top Swing Opportunities (`/opportunities`)
- **Scan Markets** button → triggers full AI scan
- 5 ranked signal cards, each showing:
  - Symbol, sector, direction (BUY/SELL), asset type
  - Entry price, stop loss, Target 1, Target 2
  - Risk:Reward ratio, allocation %, quantity
  - AI Score gauge (0–100 with conic gradient)
  - 5 confidence bars (Technical, Momentum, Volume, Rel. Strength, Confidence)
  - AI-generated trade thesis paragraph
  - "Paper Trade" execution button

### 💼 Page 3: Portfolio (`/portfolio`)
- Total capital, invested, available cash
- Realized P&L, unrealized P&L
- Win/loss ratio
- Sector allocation breakdown
- Withdrawal planner (suggests profit-taking at 5/10/20% thresholds)

### 📂 Page 4: Open Trades (`/trades/open`)
- Table of all open positions
- Live P&L per position
- Close position button with current market price

### 📜 Page 5: Closed Trades (`/trades/closed`)
- Trade journal with entry/exit dates
- P&L amount and percentage
- Exit reason (stop_loss, target_hit, trailing_stop, manual)
- Holding period in days

### 🤖 Page 6: AI Predictions (`/ai`)
- Market regime detection with reasoning
- Strategy recommendations per regime
- Confidence breakdown visualization

### 🧪 Page 7: Backtesting (`/backtest`)
- Symbol selector + strategy dropdown (3 strategies)
- Period selection (6mo, 1y, 2y)
- Capital and risk-per-trade inputs
- Results: total return, CAGR, Sharpe, max drawdown, win rate, profit factor
- Equity curve chart
- Trade list table

### 🛡️ Page 8: Risk Analytics (`/risk`)
- Portfolio heat gauge (current % vs 6% max)
- Max drawdown tracker
- Active risk rules with status badges
- Position-level risk breakdown

### 📊 Page 9: Sector Strength (`/sectors`)
- Heatmap grid of all NSE sectors
- 1-month relative performance
- Color-coded: green (strong) → red (weak)
- Sector rotation strategy guidance

### 📈 Page 10: Options Heatmap (`/options`)
- NIFTY Put-Call Ratio (PCR)
- Max Pain level
- OI distribution visualization (call vs put bars)
- *(Illustrative data — needs broker API for live)*

### ⚙️ Page 11: Settings (`/settings`)
- Dark/Light theme toggle
- Paper/Live trading mode selector
- Capital, risk per trade, max positions, sector limit inputs
- Notification toggles (signals, stop loss, targets, regime change)

---

## 5. Trading Engine Deep Dive

### 5.1 Technical Analyzer — 14 Indicators

[Source: technical.py](file:///Users/robinkumar/Desktop/tradingbot/backend/app/engine/technical.py)

| Category | Indicator | Parameters | Purpose |
|----------|-----------|------------|---------|
| **Trend** | EMA 9 | span=9 | Short-term trend |
| | EMA 20 | span=20 | Swing trend |
| | EMA 50 | span=50 | Medium trend |
| | SMA 200 | window=200 | Long-term trend |
| | ADX | period=14 | Trend strength (>25 = strong) |
| **Momentum** | RSI | period=14 | Overbought/oversold |
| | MACD | 12,26,9 | Momentum crossovers |
| | Stochastic | K=14, D=3 | Mean reversion timing |
| **Volatility** | ATR | period=14 | Stop loss sizing |
| | Bollinger Bands | 20, 2σ | Squeeze/expansion |
| **Volume** | Volume Ratio | 20-day SMA | Spike detection |
| | OBV | cumulative | Accumulation/distribution |
| | VWAP (approx) | typical price | Institutional levels |
| **Structure** | Support/Resistance | Fibonacci 0.618/0.786 | Key price levels |

**Composite Scores** computed from indicators:
- **Trend Score** (0–100): EMA alignment + price position vs MAs
- **Momentum Score** (0–100): RSI zone + MACD crossover + OBV trend  
- **Volume Score** (0–100): Volume ratio thresholds + OBV confirmation

### 5.2 AI Scorer — 7-Component Ensemble

[Source: ai_scorer.py](file:///Users/robinkumar/Desktop/tradingbot/backend/app/engine/ai_scorer.py)

```mermaid
graph LR
    subgraph Inputs
        TA_Data["TA Data (14 indicators)"]
        NIFTY["NIFTY 50 Data"]
        Regime["Market Regime"]
    end
    
    subgraph Scoring["Weighted Ensemble (0-100)"]
        M["Momentum 20%"]
        T["Trend 20%"]
        V["Volume 15%"]
        RS["Rel. Strength 15%"]
        BQ["Breakout 10%"]
        RR["Risk-Reward 10%"]
        MR["Regime 10%"]
    end
    
    subgraph Output
        Score["AI Score"]
        Conf["Confidence"]
        Dir["Direction BUY/SELL"]
        Risk["Risk Level"]
        Thesis["Trade Thesis"]
    end
    
    TA_Data --> M & T & V & BQ & RR
    NIFTY --> RS
    Regime --> MR
    M & T & V & RS & BQ & RR & MR --> Score
    Score --> Conf & Dir & Risk & Thesis
```

| Component | Weight | Scoring Logic |
|-----------|--------|---------------|
| **Technical Momentum** | 20% | RSI sweet spot (55–70: +25), MACD bullish (+15), Stochastic alignment |
| **Trend Alignment** | 20% | Perfect EMA stack 9>20>50 (+20), Price>EMA20 (+10), ADX>25 (+10) |
| **Volume Confirmation** | 15% | Vol ratio >2.5x (+30), >2x (+25), >1.5x (+15), <0.5x (-20) |
| **Relative Strength** | 15% | Stock 20d change vs NIFTY 20d change. Outperform >10% (+30) |
| **Breakout Quality** | 10% | 20-day high breakout (+25), volume-confirmed (+15), RSI OK (+10) |
| **Risk-Reward** | 10% | ATR% in 1–3% range (+15), Fibonacci R:R >3 (+25), >2 (+15) |
| **Market Regime** | 10% | Bullish (+25), Bearish (-15, but RSI<30 gets +20), Volatile (-10) |

**Direction Logic**: Majority vote of 4 signals (Price vs EMA20, RSI level, MACD histogram sign, Market regime)

**Confidence** = `AI Score - (Standard Deviation of component scores × 0.5)` — penalizes inconsistent setups

### 5.3 Risk Manager

[Source: risk.py](file:///Users/robinkumar/Desktop/tradingbot/backend/app/engine/risk.py)

```mermaid
graph TD
    Entry["Entry Price"] --> SL["Stop Loss = Entry - 2×ATR"]
    SL --> RPS["Risk Per Share = Entry - SL"]
    
    Capital["Available Capital"] --> RB["Risk Budget = Capital × 2%"]
    RB --> ARB["Adjusted Budget"]
    Confidence --> ARB
    Heat["Portfolio Heat"] --> ARB
    
    ARB --> Qty["Quantity = Budget ÷ Risk/Share"]
    Qty --> Cap["Cap at 20% of capital"]
    
    SL --> T1["Target 1 = Entry + 2×Risk"]
    SL --> T2["Target 2 = Entry + 3.5×Risk"]
    
    T1 --> RR["R:R Ratio = Reward ÷ Risk"]
```

**Hard Rules (enforced before every trade)**:

| Rule | Limit | Action if Breached |
|------|-------|--------------------|
| Risk per trade | Max 2% of capital | Reduce quantity |
| Single position size | Max 20% of capital | Cap investment |
| Portfolio heat | Max 6% total | Reduce new position sizes |
| Sector concentration | Max 30% per sector | Skip trade |
| Simultaneous positions | Max 10 | Reduce sizing by 50% |
| Risk:Reward minimum | 1.5x | Skip trade entirely |

**Trailing Stop**: After position profits, trail at `max_price - 1.5×ATR`. Never lowers.

### 5.4 Backtesting Engine — 3 Strategies

[Source: backtest.py](file:///Users/robinkumar/Desktop/tradingbot/backend/app/engine/backtest.py)

| Strategy | Entry Conditions | Exit Conditions | Max Hold |
|----------|-----------------|-----------------|----------|
| **Swing Momentum** | Price > EMA20 > EMA50 + RSI 50–72 + MACD histogram > 0 + Volume > 1.2x | Price < EMA20, RSI > 78, stop hit, or target hit | 30 days |
| **Breakout** | Price > 20-day high + Volume > 1.5x average | Trailing stop (2×ATR), target (3×risk), or time limit | 25 days |
| **Mean Reversion** | RSI < 30 + Price > SMA 200 | RSI > 65, stop hit, or time limit | 20 days |

**Metrics computed**: Total Return, CAGR, Sharpe Ratio, Max Drawdown, Win Rate, Profit Factor, Avg Holding Days, Equity Curve

---

## 6. Data Flow Diagrams

### 6.1 Trade Execution Flow (Paper Trading)

```mermaid
sequenceDiagram
    participant User
    participant FE as Frontend
    participant API as FastAPI
    participant SG as SignalGenerator
    participant DB as SQLite

    User->>FE: Click "Paper Trade" on signal #3
    FE->>API: POST /api/trades/execute/3
    API->>SG: execute_signal(db, signal_id=3)
    SG->>DB: SELECT TradeSignal WHERE id=3
    SG->>DB: SELECT Portfolio
    
    Note over SG: Validate: signal active? capital sufficient?
    
    SG->>SG: Adjust qty if capital < needed
    SG->>DB: INSERT Position (open)
    SG->>DB: UPDATE signal.status = "executed"
    SG->>DB: UPDATE portfolio (cash -= invested)
    SG-->>API: {position_id, symbol, qty, entry}
    API-->>FE: JSON response
    FE->>User: Show success + update UI
```

### 6.2 Position Close Flow

```mermaid
sequenceDiagram
    participant User
    participant FE as Frontend
    participant API as FastAPI
    participant SG as SignalGenerator
    participant YF as yfinance
    participant DB as SQLite

    User->>FE: Click "Close" on RELIANCE position
    FE->>API: POST /api/trades/close/7
    API->>SG: close_position(db, position_id=7)
    SG->>YF: get_current_price("RELIANCE")
    YF-->>SG: ₹1,342.00
    
    SG->>SG: P&L = (exit - entry) × qty
    SG->>DB: UPDATE position (closed, exit_price, pnl)
    SG->>DB: UPDATE portfolio (cash += invested + pnl)
    SG->>DB: UPDATE portfolio win/loss counts
    SG-->>API: {pnl: +₹4,200, pnl_pct: +2.8%}
    API-->>FE: JSON
    FE->>User: Show P&L result
```

### 6.3 Market Regime Detection

```mermaid
flowchart TD
    A["Fetch NIFTY 50 (6-month OHLCV)"] --> B["Run Technical Analysis"]
    B --> C["Fetch India VIX"]
    
    C --> D{VIX > 25?}
    D -->|Yes| E["🔴 VOLATILE"]
    D -->|No| F{NIFTY Trend?}
    
    F --> G{Price > EMA20 > EMA50 AND 20d change > 2%?}
    G -->|Yes| H{VIX < 18?}
    H -->|Yes| I["🟢 BULLISH"]
    H -->|No| J["🟡 SIDEWAYS"]
    
    G -->|No| K{Price < EMA20 < EMA50 AND 20d change < -2%?}
    K -->|Yes| L["🔴 BEARISH"]
    K -->|No| J
```

---

## 7. Tech Stack Detail

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Next.js 15 (App Router) | SSR, routing, React 19 |
| **Styling** | TailwindCSS + Custom CSS | Glassmorphism design system |
| **State** | Zustand | Global stores (theme, portfolio, signals) |
| **Icons** | Lucide React | Consistent iconography |
| **Backend** | FastAPI (Python 3.12) | Async REST API + WebSocket |
| **ORM** | SQLAlchemy 2.0 (async) | Database abstraction |
| **Database** | SQLite + aiosqlite | Persistent storage |
| **Data** | yfinance 1.3.0 | NSE OHLCV data |
| **Math** | NumPy + Pandas | Indicator computation |
| **Config** | Pydantic Settings | Type-safe env config |
| **Deploy** | Docker Compose | Container orchestration |

---

## 8. Database Schema

```mermaid
erDiagram
    Portfolio ||--o{ PortfolioSnapshot : "daily snapshots"
    TradeSignal ||--o{ Position : "executed as"
    
    TradeSignal {
        int id PK
        string symbol
        string direction "BUY/SELL"
        string sector
        float entry_price
        float stop_loss
        float target_1
        float target_2
        float ai_score "0-100"
        float confidence "0-100"
        int quantity
        string thesis
        string status "active/executed/expired"
        datetime expires_at
    }
    
    Position {
        int id PK
        int signal_id FK
        string symbol
        float entry_price
        float current_price
        float exit_price
        float stop_loss
        float trailing_stop
        int quantity
        float pnl
        float pnl_pct
        string status "open/closed"
        string exit_reason
        datetime closed_at
    }
    
    Portfolio {
        int id PK
        float total_capital "₹300000"
        float invested_amount
        float available_cash
        float realized_pnl
        float unrealized_pnl
        float current_heat
        int win_count
        int loss_count
        string trading_mode "paper"
    }
    
    PortfolioSnapshot {
        int id PK
        datetime date
        float total_value
        float pnl
        int open_positions
    }
```

---

## 9. API Reference

| Method | Endpoint | Description | Response |
|--------|----------|-------------|----------|
| `GET` | `/` | Health check | `{name, version, status, capital}` |
| `POST` | `/api/trades/scan` | **Run full AI scan** | `{signals: [...5 trades]}` |
| `GET` | `/api/trades/top5` | Get cached signals | `{signals: [...]}` |
| `POST` | `/api/trades/execute/{id}` | Paper trade a signal | `{position_id, symbol, qty}` |
| `POST` | `/api/trades/close/{id}` | Close a position | `{pnl, pnl_pct, exit_price}` |
| `GET` | `/api/trades/positions` | Open positions | `{positions: [...]}` |
| `GET` | `/api/trades/closed` | Closed trade journal | `{positions: [...]}` |
| `GET` | `/api/portfolio` | Portfolio state | `{capital, cash, pnl, ...}` |
| `GET` | `/api/portfolio/analytics` | Risk analytics | `{heat, drawdown, rules}` |
| `GET` | `/api/market/overview` | Market + regime | `{regime, nifty, vix}` |
| `GET` | `/api/market/sectors` | Sector strength | `{sectors: [...]}` |
| `POST` | `/api/backtest/run` | Run backtest | `{return, sharpe, trades}` |
| `WS` | `/ws` | Real-time updates | Streaming JSON |

---

## 10. File Map (40 files)

```
tradingbot/
├── backend/                              # Python FastAPI
│   ├── app/
│   │   ├── main.py                      # FastAPI app, CORS, lifecycle
│   │   ├── config.py                    # Pydantic settings (capital, risk)
│   │   ├── database.py                  # Async SQLAlchemy engine
│   │   ├── models/
│   │   │   ├── trade.py                 # TradeSignal + Position tables
│   │   │   ├── portfolio.py             # Portfolio + Snapshot tables
│   │   │   └── market.py               # MarketRegime + BacktestResult
│   │   ├── api/
│   │   │   ├── trades.py               # /api/trades/* endpoints
│   │   │   ├── portfolio.py            # /api/portfolio/* endpoints
│   │   │   ├── market.py               # /api/market/* endpoints
│   │   │   ├── backtest.py             # /api/backtest/* endpoints
│   │   │   └── websocket.py            # WebSocket connection manager
│   │   ├── engine/
│   │   │   ├── technical.py            # 14 TA indicators (309 lines)
│   │   │   ├── ai_scorer.py            # 7-component AI scoring (426 lines)
│   │   │   ├── scanner.py              # Market scanner orchestrator (349 lines)
│   │   │   ├── risk.py                 # Position sizing + risk rules (240 lines)
│   │   │   ├── signals.py              # Signal generation + execution (315 lines)
│   │   │   └── backtest.py             # 3-strategy backtester (402 lines)
│   │   └── data/
│   │       ├── providers.py            # yfinance data fetcher (bulk + cache)
│   │       ├── universe.py             # 150+ NSE F&O stocks + sectors
│   │       └── nse.py                  # NIFTY weights, lot sizes
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                             # Next.js 15
│   └── src/
│       ├── app/
│       │   ├── layout.tsx              # Root layout + sidebar
│       │   ├── globals.css             # Design system (330 lines)
│       │   ├── page.tsx                # Market Overview
│       │   ├── opportunities/page.tsx  # Top 5 Trades
│       │   ├── portfolio/page.tsx      # Portfolio Tracker
│       │   ├── trades/open/page.tsx    # Open Positions
│       │   ├── trades/closed/page.tsx  # Trade Journal
│       │   ├── ai/page.tsx             # AI Predictions
│       │   ├── backtest/page.tsx        # Backtesting Engine
│       │   ├── risk/page.tsx           # Risk Analytics
│       │   ├── sectors/page.tsx        # Sector Strength
│       │   ├── options/page.tsx        # Options Heatmap
│       │   └── settings/page.tsx       # Settings
│       ├── lib/api.ts                  # Type-safe API client
│       ├── stores/index.ts             # Zustand stores
│       └── components/Sidebar.tsx      # Navigation sidebar
├── docker-compose.yml
└── README.md
```

---

## 11. Configuration

All settings in [config.py](file:///Users/robinkumar/Desktop/tradingbot/backend/app/config.py), loaded from `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./data/trading.db` | Database connection |
| `INITIAL_CAPITAL` | `300000` | Starting capital in ₹ |
| `MAX_RISK_PER_TRADE` | `0.02` | 2% risk per trade |
| `MAX_SECTOR_EXPOSURE` | `0.30` | 30% max in one sector |
| `MAX_PORTFOLIO_HEAT` | `0.06` | 6% max total risk |
| `TRADING_MODE` | `paper` | paper or live |
| `ZERODHA_API_KEY` | `None` | For live trading (future) |
| `TELEGRAM_BOT_TOKEN` | `None` | For notifications (future) |

---

## 12. Known Limitations & Future Roadmap

| Limitation | Impact | Future Fix |
|-----------|--------|------------|
| yfinance data is 1–5 min delayed | OK for swing trading, not scalping | Broker API (Zerodha/Angel One) |
| SQLite single-writer | Fine for single user | Migrate to PostgreSQL |
| No real order execution | Paper trading only | Broker integration |
| Options data is illustrative | Static OI display | NSE data feed or broker API |
| No Telegram notifications | Manual monitoring needed | Telegram bot integration |
| No scheduled auto-scans | Must click "Scan" manually | APScheduler pre-market job |

> [!TIP]
> **To extend the platform**: Add a broker adapter in `backend/app/broker/` implementing `execute_order()`, `get_positions()`, and `get_order_status()`. Wire it into `signals.py:execute_signal()` when `TRADING_MODE=live`.
