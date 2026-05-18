'use client';

import { useEffect, useState } from 'react';
import { portfolioAPI } from '@/lib/api';
import { ShieldAlert, RefreshCw, TrendingDown, AlertTriangle, Activity } from 'lucide-react';

export default function RiskPage() {
  const [portfolio, setPortfolio] = useState<any>(null);
  const [analytics, setAnalytics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { loadData(); }, []);

  async function loadData() {
    setLoading(true);
    try {
      const [p, a] = await Promise.allSettled([
        portfolioAPI.get(),
        portfolioAPI.getAnalytics(),
      ]);
      if (p.status === 'fulfilled') setPortfolio(p.value);
      if (a.status === 'fulfilled') setAnalytics(a.value);
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  const heat = portfolio?.portfolio_heat || 0;
  const heatColor = heat < 3 ? 'var(--profit)' : heat < 5 ? 'var(--warning)' : 'var(--loss)';
  const heatLabel = heat < 3 ? 'Safe' : heat < 5 ? 'Moderate' : 'High Risk';

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Risk Analytics</h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            Portfolio risk exposure & performance metrics
          </p>
        </div>
        <button onClick={loadData} disabled={loading} className="btn-primary">
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} /> Refresh
        </button>
      </div>

      {/* Risk Dashboard */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Portfolio Heat */}
        <div className="glass-card p-6">
          <h3 className="text-xs uppercase tracking-wider mb-4" style={{ color: 'var(--text-muted)' }}>
            Portfolio Heat
          </h3>
          <div className="flex items-center gap-4">
            <div className="relative w-24 h-24">
              <svg className="w-24 h-24 -rotate-90" viewBox="0 0 100 100">
                <circle cx="50" cy="50" r="40" fill="none" stroke="var(--bg-primary)" strokeWidth="8" />
                <circle cx="50" cy="50" r="40" fill="none" stroke={heatColor} strokeWidth="8"
                  strokeDasharray={`${(heat / 10) * 251.33} 251.33`}
                  strokeLinecap="round" />
              </svg>
              <div className="absolute inset-0 flex items-center justify-center">
                <span className="text-2xl font-bold mono" style={{ color: heatColor }}>{heat.toFixed(1)}%</span>
              </div>
            </div>
            <div>
              <p className="font-bold text-lg" style={{ color: heatColor }}>{heatLabel}</p>
              <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
                Max allowed: 6%
              </p>
            </div>
          </div>
        </div>

        {/* Max Drawdown */}
        <div className="glass-card p-6">
          <h3 className="text-xs uppercase tracking-wider mb-4" style={{ color: 'var(--text-muted)' }}>
            Max Drawdown
          </h3>
          <div className="flex items-center gap-3">
            <TrendingDown className="w-10 h-10" style={{ color: 'var(--loss)' }} />
            <div>
              <p className="text-3xl font-bold mono loss-text">
                {(portfolio?.max_drawdown || 0).toFixed(2)}%
              </p>
              <p className="text-xs" style={{ color: 'var(--text-muted)' }}>From peak</p>
            </div>
          </div>
        </div>

        {/* Risk Per Trade */}
        <div className="glass-card p-6">
          <h3 className="text-xs uppercase tracking-wider mb-4" style={{ color: 'var(--text-muted)' }}>
            Risk Config
          </h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-sm" style={{ color: 'var(--text-secondary)' }}>Per Trade Risk</span>
              <span className="mono font-bold">2.0%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm" style={{ color: 'var(--text-secondary)' }}>Max Sector Exposure</span>
              <span className="mono font-bold">30%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm" style={{ color: 'var(--text-secondary)' }}>Max Positions</span>
              <span className="mono font-bold">10</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm" style={{ color: 'var(--text-secondary)' }}>Daily Loss Limit</span>
              <span className="mono font-bold">₹6,000</span>
            </div>
          </div>
        </div>
      </div>

      {/* Performance Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="glass-card p-5 text-center">
          <p className="text-xs uppercase" style={{ color: 'var(--text-muted)' }}>Avg Win</p>
          <p className="text-xl font-bold mono profit-text">₹{(analytics?.avg_win || 0).toLocaleString('en-IN')}</p>
        </div>
        <div className="glass-card p-5 text-center">
          <p className="text-xs uppercase" style={{ color: 'var(--text-muted)' }}>Avg Loss</p>
          <p className="text-xl font-bold mono loss-text">₹{(analytics?.avg_loss || 0).toLocaleString('en-IN')}</p>
        </div>
        <div className="glass-card p-5 text-center">
          <p className="text-xs uppercase" style={{ color: 'var(--text-muted)' }}>Profit Factor</p>
          <p className="text-xl font-bold mono" style={{
            color: (analytics?.profit_factor || 0) > 1 ? 'var(--profit)' : 'var(--loss)'
          }}>{(analytics?.profit_factor || 0).toFixed(2)}</p>
        </div>
        <div className="glass-card p-5 text-center">
          <p className="text-xs uppercase" style={{ color: 'var(--text-muted)' }}>Avg Hold</p>
          <p className="text-xl font-bold mono">{(analytics?.avg_holding_days || 0).toFixed(0)} days</p>
        </div>
      </div>

      {/* Risk Rules */}
      <div className="glass-card p-6">
        <div className="flex items-center gap-2 mb-4">
          <AlertTriangle className="w-5 h-5" style={{ color: 'var(--warning)' }} />
          <h3 className="font-semibold">Active Risk Rules</h3>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {[
            { rule: 'Max 2% risk per trade', status: 'active', ok: true },
            { rule: 'Max 6% total portfolio heat', status: heat < 6 ? 'ok' : 'warning', ok: heat < 6 },
            { rule: 'Max 30% sector concentration', status: 'active', ok: true },
            { rule: 'Daily max loss ₹6,000 circuit breaker', status: 'active', ok: true },
            { rule: 'Trailing stop loss automation', status: 'active', ok: true },
            { rule: 'Reduce size in high volatility (VIX > 25)', status: 'active', ok: true },
            { rule: 'Max 10 simultaneous positions', status: 'active', ok: true },
            { rule: 'Max 20% capital in single position', status: 'active', ok: true },
          ].map((item, i) => (
            <div key={i} className="flex items-center gap-3 p-3 rounded-lg" style={{ background: 'var(--bg-primary)' }}>
              <div className="w-2 h-2 rounded-full" style={{ background: item.ok ? 'var(--profit)' : 'var(--warning)' }} />
              <span className="text-sm" style={{ color: 'var(--text-secondary)' }}>{item.rule}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
