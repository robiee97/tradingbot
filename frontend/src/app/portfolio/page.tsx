'use client';

import { useEffect, useState } from 'react';
import { portfolioAPI } from '@/lib/api';
import { Briefcase, TrendingUp, TrendingDown, PieChart, RefreshCw, IndianRupee, Trophy, XCircle } from 'lucide-react';

export default function PortfolioPage() {
  const [portfolio, setPortfolio] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { loadData(); }, []);

  async function loadData() {
    setLoading(true);
    try {
      const data = await portfolioAPI.get();
      setPortfolio(data);
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  const pnl = portfolio?.total_pnl || 0;
  const pnlPct = portfolio?.total_pnl_pct || 0;
  const sectorData = portfolio?.sector_allocation || {};
  const withdrawal = portfolio?.withdrawal_suggestion;

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Portfolio Tracker</h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            Capital: ₹3,00,000 INR • Paper Trading
          </p>
        </div>
        <button onClick={loadData} disabled={loading} className="btn-primary">
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      {/* Capital Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard icon={IndianRupee} label="Total Capital" value={`₹${(portfolio?.total_capital || 300000).toLocaleString('en-IN')}`} />
        <StatCard icon={Briefcase} label="Invested" value={`₹${(portfolio?.invested_amount || 0).toLocaleString('en-IN')}`} color="var(--accent-light)" />
        <StatCard icon={IndianRupee} label="Available Cash" value={`₹${(portfolio?.available_cash || 300000).toLocaleString('en-IN')}`} color="var(--info)" />
        <StatCard
          icon={pnl >= 0 ? TrendingUp : TrendingDown}
          label="Total P&L"
          value={`${pnl >= 0 ? '+' : ''}₹${pnl.toLocaleString('en-IN')}`}
          subtitle={`${pnlPct >= 0 ? '+' : ''}${pnlPct.toFixed(2)}%`}
          color={pnl >= 0 ? 'var(--profit)' : 'var(--loss)'}
        />
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-6 gap-4">
        <MiniStat label="Total Trades" value={portfolio?.total_trades || 0} />
        <MiniStat label="Win Rate" value={`${portfolio?.win_rate || 0}%`} color="var(--profit)" />
        <MiniStat label="Open Positions" value={portfolio?.open_positions || 0} />
        <MiniStat label="Realized P&L" value={`₹${(portfolio?.realized_pnl || 0).toLocaleString('en-IN')}`}
          color={(portfolio?.realized_pnl || 0) >= 0 ? 'var(--profit)' : 'var(--loss)'} />
        <MiniStat label="Best Trade" value={`₹${(portfolio?.best_trade || 0).toLocaleString('en-IN')}`} color="var(--profit)" />
        <MiniStat label="Worst Trade" value={`₹${(portfolio?.worst_trade || 0).toLocaleString('en-IN')}`} color="var(--loss)" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Sector Allocation */}
        <div className="glass-card p-6">
          <div className="flex items-center gap-2 mb-4">
            <PieChart className="w-5 h-5" style={{ color: 'var(--accent-light)' }} />
            <h3 className="font-semibold">Sector Allocation</h3>
          </div>
          {Object.keys(sectorData).length === 0 ? (
            <p className="text-sm" style={{ color: 'var(--text-muted)' }}>No positions yet</p>
          ) : (
            <div className="space-y-3">
              {Object.entries(sectorData).map(([sector, pct]: [string, any]) => (
                <div key={sector}>
                  <div className="flex justify-between text-sm mb-1">
                    <span>{sector}</span>
                    <span className="mono font-bold">{pct}%</span>
                  </div>
                  <div className="h-2 rounded-full" style={{ background: 'var(--bg-primary)' }}>
                    <div className="h-full rounded-full" style={{
                      width: `${Math.min(pct, 100)}%`,
                      background: pct > 25 ? 'var(--warning)' : 'var(--accent-light)',
                    }} />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Withdrawal Suggestion */}
        <div className="glass-card p-6">
          <div className="flex items-center gap-2 mb-4">
            <Trophy className="w-5 h-5" style={{ color: 'var(--warning)' }} />
            <h3 className="font-semibold">Withdrawal Planner</h3>
          </div>
          <div className="p-4 rounded-xl" style={{ background: 'var(--bg-primary)' }}>
            <p className="text-2xl font-bold mono" style={{ color: 'var(--profit)' }}>
              ₹{(withdrawal?.withdraw || 0).toLocaleString('en-IN')}
            </p>
            <p className="text-sm mt-2" style={{ color: 'var(--text-secondary)' }}>
              {withdrawal?.reason || 'No profits to withdraw yet. Keep trading!'}
            </p>
            {withdrawal?.remaining_capital > 0 && (
              <p className="text-xs mt-2" style={{ color: 'var(--text-muted)' }}>
                Remaining capital: ₹{withdrawal.remaining_capital.toLocaleString('en-IN')}
              </p>
            )}
          </div>

          <div className="mt-4 p-4 rounded-xl" style={{ background: 'var(--info-bg)' }}>
            <p className="text-xs font-medium" style={{ color: 'var(--info)' }}>
              💡 Portfolio Heat: {portfolio?.portfolio_heat || 0}%
            </p>
            <p className="text-xs mt-1" style={{ color: 'var(--text-secondary)' }}>
              {(portfolio?.portfolio_heat || 0) < 3 ? 'Safe — room for more positions' :
                (portfolio?.portfolio_heat || 0) < 5 ? 'Moderate — approaching limit' :
                'High — reduce exposure or avoid new trades'}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

function StatCard({ icon: Icon, label, value, subtitle, color }: any) {
  return (
    <div className="glass-card p-5">
      <div className="flex items-center gap-2 mb-2">
        <Icon className="w-5 h-5" style={{ color: color || 'var(--text-muted)' }} />
        <span className="text-xs font-medium uppercase" style={{ color: 'var(--text-muted)' }}>{label}</span>
      </div>
      <p className="text-2xl font-bold mono" style={{ color: color || 'var(--text-primary)' }}>{value}</p>
      {subtitle && <p className="text-sm mono font-semibold" style={{ color }}>{subtitle}</p>}
    </div>
  );
}

function MiniStat({ label, value, color }: any) {
  return (
    <div className="glass-card p-4 text-center">
      <p className="text-[10px] uppercase" style={{ color: 'var(--text-muted)' }}>{label}</p>
      <p className="text-lg font-bold mono" style={{ color: color || 'var(--text-primary)' }}>{value}</p>
    </div>
  );
}
