'use client';

import { useEffect, useState } from 'react';
import { marketAPI, portfolioAPI, tradeAPI } from '@/lib/api';
import {
  TrendingUp, TrendingDown, Activity, Zap,
  ArrowUpRight, ArrowDownRight, BarChart3, Shield,
  RefreshCw, AlertTriangle, IndianRupee
} from 'lucide-react';

interface IndexData {
  name: string;
  price: number;
  change: number;
  change_pct: number;
}

export default function MarketOverview() {
  const [overview, setOverview] = useState<any>(null);
  const [portfolio, setPortfolio] = useState<any>(null);
  const [signals, setSignals] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadData();
  }, []);

  async function loadData() {
    setLoading(true);
    setError(null);
    try {
      const [overviewData, portfolioData, signalData] = await Promise.allSettled([
        marketAPI.getOverview(),
        portfolioAPI.get(),
        tradeAPI.getTop5(),
      ]);

      if (overviewData.status === 'fulfilled') setOverview(overviewData.value);
      if (portfolioData.status === 'fulfilled') setPortfolio(portfolioData.value);
      if (signalData.status === 'fulfilled') {
        setSignals(signalData.value.signals || []);
      }
    } catch (e: any) {
      setError(e.message);
    }
    setLoading(false);
  }

  const regimeConfig: Record<string, { color: string; icon: any; bg: string }> = {
    bullish: { color: 'var(--profit)', icon: TrendingUp, bg: 'var(--profit-bg)' },
    bearish: { color: 'var(--loss)', icon: TrendingDown, bg: 'var(--loss-bg)' },
    sideways: { color: 'var(--warning)', icon: Activity, bg: 'var(--warning-bg)' },
    volatile: { color: 'var(--loss)', icon: Zap, bg: 'var(--loss-bg)' },
    neutral: { color: 'var(--text-secondary)', icon: BarChart3, bg: 'var(--info-bg)' },
  };

  const regime = overview?.regime?.regime || 'neutral';
  const regimeStyle = regimeConfig[regime] || regimeConfig.neutral;
  const RegimeIcon = regimeStyle.icon;

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'var(--text-primary)' }}>
            Market Overview
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            NSE India • Swing Trading Dashboard
          </p>
        </div>
        <button
          onClick={loadData}
          disabled={loading}
          className="btn-primary"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          {loading ? 'Loading...' : 'Refresh'}
        </button>
      </div>

      {error && (
        <div className="glass-card p-4 flex items-center gap-3" style={{ borderColor: 'var(--loss)' }}>
          <AlertTriangle className="w-5 h-5" style={{ color: 'var(--loss)' }} />
          <div>
            <p className="font-semibold" style={{ color: 'var(--loss)' }}>Connection Error</p>
            <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>
              Backend not running. Start with: <code className="mono text-xs">cd backend && uvicorn app.main:app --reload</code>
            </p>
          </div>
        </div>
      )}

      {/* Market Regime Banner */}
      <div className="glass-card p-6 animate-pulse-glow">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div
              className="w-14 h-14 rounded-2xl flex items-center justify-center"
              style={{ background: regimeStyle.bg }}
            >
              <RegimeIcon className="w-7 h-7" style={{ color: regimeStyle.color }} />
            </div>
            <div>
              <p className="text-xs font-medium uppercase tracking-wider" style={{ color: 'var(--text-muted)' }}>
                Market Regime
              </p>
              <h2 className="text-2xl font-bold capitalize" style={{ color: regimeStyle.color }}>
                {regime}
              </h2>
            </div>
          </div>
          <div className="flex items-center gap-6">
            <div className="text-right">
              <p className="text-xs" style={{ color: 'var(--text-muted)' }}>India VIX</p>
              <p className="text-xl font-bold mono" style={{ color: 'var(--text-primary)' }}>
                {overview?.regime?.india_vix?.toFixed(1) || '—'}
              </p>
            </div>
            <div className="text-right">
              <p className="text-xs" style={{ color: 'var(--text-muted)' }}>NIFTY Trend</p>
              <p className="text-xl font-bold capitalize" style={{
                color: overview?.regime?.nifty_trend === 'up' ? 'var(--profit)' :
                  overview?.regime?.nifty_trend === 'down' ? 'var(--loss)' : 'var(--warning)'
              }}>
                {overview?.regime?.nifty_trend || '—'}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Index Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {overview?.indices && Object.values(overview.indices).map((idx: any) => (
          <div key={idx.name} className="glass-card p-5">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-medium uppercase" style={{ color: 'var(--text-muted)' }}>
                {idx.name}
              </span>
              {idx.change_pct >= 0 ? (
                <ArrowUpRight className="w-5 h-5" style={{ color: 'var(--profit)' }} />
              ) : (
                <ArrowDownRight className="w-5 h-5" style={{ color: 'var(--loss)' }} />
              )}
            </div>
            <p className="text-2xl font-bold mono" style={{ color: 'var(--text-primary)' }}>
              {idx.price?.toLocaleString('en-IN', { maximumFractionDigits: 0 })}
            </p>
            <div className="flex items-center gap-2 mt-1">
              <span className={`text-sm font-semibold mono ${idx.change_pct >= 0 ? 'profit-text' : 'loss-text'}`}>
                {idx.change_pct >= 0 ? '+' : ''}{idx.change_pct?.toFixed(2)}%
              </span>
              <span className="text-sm mono" style={{ color: 'var(--text-muted)' }}>
                ({idx.change >= 0 ? '+' : ''}{idx.change?.toFixed(0)})
              </span>
            </div>
          </div>
        ))}
        {!overview?.indices && !loading && (
          <>
            {[1, 2, 3].map((i) => (
              <div key={i} className="glass-card p-5 shimmer">
                <div className="h-4 w-24 rounded" style={{ background: 'var(--bg-card-hover)' }} />
                <div className="h-8 w-32 mt-3 rounded" style={{ background: 'var(--bg-card-hover)' }} />
                <div className="h-4 w-20 mt-2 rounded" style={{ background: 'var(--bg-card-hover)' }} />
              </div>
            ))}
          </>
        )}
      </div>

      {/* Portfolio Summary & Top Signals */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
        {/* Portfolio Card */}
        <div className="lg:col-span-2 glass-card p-6">
          <div className="flex items-center gap-2 mb-4">
            <IndianRupee className="w-5 h-5" style={{ color: 'var(--accent-light)' }} />
            <h3 className="font-semibold" style={{ color: 'var(--text-primary)' }}>Portfolio</h3>
            <span className="badge badge-accent ml-auto">PAPER</span>
          </div>

          <div className="space-y-4">
            <div>
              <p className="text-xs" style={{ color: 'var(--text-muted)' }}>Total Capital</p>
              <p className="text-3xl font-bold mono" style={{ color: 'var(--text-primary)' }}>
                ₹{(portfolio?.total_capital || 300000).toLocaleString('en-IN')}
              </p>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="p-3 rounded-xl" style={{ background: 'var(--bg-primary)' }}>
                <p className="text-xs" style={{ color: 'var(--text-muted)' }}>Invested</p>
                <p className="text-lg font-bold mono" style={{ color: 'var(--text-primary)' }}>
                  ₹{(portfolio?.invested_amount || 0).toLocaleString('en-IN')}
                </p>
              </div>
              <div className="p-3 rounded-xl" style={{ background: 'var(--bg-primary)' }}>
                <p className="text-xs" style={{ color: 'var(--text-muted)' }}>Available</p>
                <p className="text-lg font-bold mono" style={{ color: 'var(--text-primary)' }}>
                  ₹{(portfolio?.available_cash || 300000).toLocaleString('en-IN')}
                </p>
              </div>
            </div>

            <div className="p-3 rounded-xl" style={{
              background: (portfolio?.total_pnl || 0) >= 0 ? 'var(--profit-bg)' : 'var(--loss-bg)'
            }}>
              <p className="text-xs" style={{ color: 'var(--text-muted)' }}>Total P&L</p>
              <div className="flex items-center gap-2">
                <p className={`text-2xl font-bold mono ${(portfolio?.total_pnl || 0) >= 0 ? 'profit-text' : 'loss-text'}`}>
                  {(portfolio?.total_pnl || 0) >= 0 ? '+' : ''}₹{(portfolio?.total_pnl || 0).toLocaleString('en-IN')}
                </p>
                <span className={`badge ${(portfolio?.total_pnl_pct || 0) >= 0 ? 'badge-profit' : 'badge-loss'}`}>
                  {(portfolio?.total_pnl_pct || 0) >= 0 ? '+' : ''}{(portfolio?.total_pnl_pct || 0).toFixed(2)}%
                </span>
              </div>
            </div>

            <div className="grid grid-cols-3 gap-2">
              <div className="text-center p-2 rounded-lg" style={{ background: 'var(--bg-primary)' }}>
                <p className="text-xs" style={{ color: 'var(--text-muted)' }}>Trades</p>
                <p className="text-lg font-bold mono">{portfolio?.total_trades || 0}</p>
              </div>
              <div className="text-center p-2 rounded-lg" style={{ background: 'var(--bg-primary)' }}>
                <p className="text-xs" style={{ color: 'var(--text-muted)' }}>Win Rate</p>
                <p className="text-lg font-bold mono profit-text">{portfolio?.win_rate || 0}%</p>
              </div>
              <div className="text-center p-2 rounded-lg" style={{ background: 'var(--bg-primary)' }}>
                <p className="text-xs" style={{ color: 'var(--text-muted)' }}>Heat</p>
                <p className="text-lg font-bold mono warning-text">{portfolio?.portfolio_heat || 0}%</p>
              </div>
            </div>
          </div>
        </div>

        {/* Top 5 Signals Preview */}
        <div className="lg:col-span-3 glass-card p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <TrendingUp className="w-5 h-5" style={{ color: 'var(--profit)' }} />
              <h3 className="font-semibold" style={{ color: 'var(--text-primary)' }}>
                Top Swing Opportunities
              </h3>
            </div>
            <a href="/opportunities" className="text-sm font-medium" style={{ color: 'var(--accent-light)' }}>
              View All →
            </a>
          </div>

          {signals.length === 0 && !loading ? (
            <div className="flex flex-col items-center justify-center py-10">
              <Activity className="w-12 h-12 mb-3" style={{ color: 'var(--text-muted)' }} />
              <p style={{ color: 'var(--text-secondary)' }}>No signals yet</p>
              <p className="text-sm" style={{ color: 'var(--text-muted)' }}>
                Start the backend to scan markets
              </p>
            </div>
          ) : (
            <div className="space-y-2">
              {signals.slice(0, 5).map((signal: any, i: number) => (
                <div
                  key={signal.id || i}
                  className="flex items-center gap-4 p-3 rounded-xl transition-all"
                  style={{ background: 'var(--bg-primary)', cursor: 'pointer' }}
                >
                  <div className="flex items-center justify-center w-8 h-8 rounded-lg font-bold text-sm"
                    style={{ background: 'var(--accent-glow)', color: 'var(--accent-light)' }}>
                    #{i + 1}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="font-bold">{signal.symbol}</span>
                      <span className={`badge ${signal.direction === 'BUY' ? 'badge-profit' : 'badge-loss'}`}>
                        {signal.direction}
                      </span>
                      <span className="badge badge-info">{signal.asset_type || 'Stock'}</span>
                    </div>
                    <p className="text-xs truncate mt-0.5" style={{ color: 'var(--text-muted)' }}>
                      {signal.sector} • R:R {signal.risk_reward}x • {signal.expected_holding_days}d hold
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="font-bold mono">₹{signal.entry_price?.toLocaleString('en-IN')}</p>
                    <div className="flex items-center gap-1 justify-end">
                      <div
                        className="score-gauge score-high"
                        style={{
                          width: '32px',
                          height: '32px',
                          fontSize: '0.65rem',
                          '--score-pct': `${signal.ai_score || signal.confidence || 0}%`,
                        } as any}
                      >
                        <span>{Math.round(signal.ai_score || signal.confidence || 0)}</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Disclaimer */}
      <div className="p-4 rounded-xl" style={{ background: 'var(--warning-bg)', border: '1px solid rgba(245, 158, 11, 0.2)' }}>
        <div className="flex items-start gap-3">
          <Shield className="w-5 h-5 mt-0.5" style={{ color: 'var(--warning)' }} />
          <div>
            <p className="text-sm font-semibold" style={{ color: 'var(--warning)' }}>
              ⚠️ Disclaimer: Not Financial Advice
            </p>
            <p className="text-xs mt-1" style={{ color: 'var(--text-secondary)' }}>
              This platform is for educational and analytical purposes only. All trades are executed in paper trading mode.
              Past performance does not guarantee future results. Trading involves substantial risk of loss.
              Always consult a qualified financial advisor before making investment decisions.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
