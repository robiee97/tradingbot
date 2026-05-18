'use client';

import { useState } from 'react';
import { backtestAPI } from '@/lib/api';
import { FlaskConical, Play, Loader2, TrendingUp, TrendingDown, BarChart3 } from 'lucide-react';

export default function BacktestPage() {
  const [symbol, setSymbol] = useState('RELIANCE');
  const [strategy, setStrategy] = useState('swing_momentum');
  const [period, setPeriod] = useState('2y');
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<any>(null);

  const strategies = [
    { value: 'swing_momentum', label: 'Swing Momentum', desc: 'EMA+RSI+MACD+Volume' },
    { value: 'breakout', label: 'Breakout', desc: '20-day high breakout with volume' },
    { value: 'mean_reversion', label: 'Mean Reversion', desc: 'RSI oversold above 200 SMA' },
  ];

  const popularStocks = [
    'RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'ICICIBANK',
    'BAJFINANCE', 'SBIN', 'TATAMOTORS', 'ITC', 'LT',
  ];

  async function runBacktest() {
    setRunning(true);
    try {
      const res = await backtestAPI.run({
        symbol, strategy, period,
        initial_capital: 300000,
        risk_per_trade: 0.02,
      });
      setResult(res);
    } catch (e) { console.error(e); }
    setRunning(false);
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold">Backtesting Engine</h1>
        <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
          Test strategies against historical NSE data
        </p>
      </div>

      {/* Config Form */}
      <div className="glass-card p-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {/* Symbol */}
          <div>
            <label className="text-xs font-medium uppercase mb-2 block" style={{ color: 'var(--text-muted)' }}>
              Symbol
            </label>
            <select
              value={symbol}
              onChange={(e) => setSymbol(e.target.value)}
              className="w-full p-3 rounded-lg"
              style={{
                background: 'var(--bg-primary)', color: 'var(--text-primary)',
                border: '1px solid var(--border)', fontSize: '0.875rem',
              }}
            >
              {popularStocks.map(s => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>

          {/* Strategy */}
          <div>
            <label className="text-xs font-medium uppercase mb-2 block" style={{ color: 'var(--text-muted)' }}>
              Strategy
            </label>
            <select
              value={strategy}
              onChange={(e) => setStrategy(e.target.value)}
              className="w-full p-3 rounded-lg"
              style={{
                background: 'var(--bg-primary)', color: 'var(--text-primary)',
                border: '1px solid var(--border)', fontSize: '0.875rem',
              }}
            >
              {strategies.map(s => <option key={s.value} value={s.value}>{s.label}</option>)}
            </select>
          </div>

          {/* Period */}
          <div>
            <label className="text-xs font-medium uppercase mb-2 block" style={{ color: 'var(--text-muted)' }}>
              Period
            </label>
            <select
              value={period}
              onChange={(e) => setPeriod(e.target.value)}
              className="w-full p-3 rounded-lg"
              style={{
                background: 'var(--bg-primary)', color: 'var(--text-primary)',
                border: '1px solid var(--border)', fontSize: '0.875rem',
              }}
            >
              <option value="6mo">6 Months</option>
              <option value="1y">1 Year</option>
              <option value="2y">2 Years</option>
              <option value="5y">5 Years</option>
            </select>
          </div>

          {/* Run Button */}
          <div className="flex items-end">
            <button onClick={runBacktest} disabled={running} className="btn-primary w-full py-3">
              {running ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
              {running ? 'Running...' : 'Run Backtest'}
            </button>
          </div>
        </div>
      </div>

      {/* Results */}
      {result && !result.error && (
        <div className="space-y-4">
          {/* Metrics */}
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
            <MetricCard label="Total Return" value={`₹${(result.total_return || 0).toLocaleString('en-IN')}`}
              subtitle={`${(result.total_return_pct || 0).toFixed(1)}%`}
              color={result.total_return >= 0 ? 'var(--profit)' : 'var(--loss)'} />
            <MetricCard label="CAGR" value={`${(result.cagr || 0).toFixed(1)}%`}
              color={(result.cagr || 0) >= 0 ? 'var(--profit)' : 'var(--loss)'} />
            <MetricCard label="Sharpe Ratio" value={(result.sharpe_ratio || 0).toFixed(2)}
              color={(result.sharpe_ratio || 0) > 1 ? 'var(--profit)' : 'var(--warning)'} />
            <MetricCard label="Max Drawdown" value={`${(result.max_drawdown_pct || 0).toFixed(1)}%`}
              color="var(--loss)" />
            <MetricCard label="Win Rate" value={`${(result.win_rate || 0).toFixed(0)}%`}
              color={(result.win_rate || 0) > 50 ? 'var(--profit)' : 'var(--loss)'} />
          </div>

          <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
            <MetricCard label="Total Trades" value={result.total_trades || 0} />
            <MetricCard label="Wins" value={result.winning_trades || 0} color="var(--profit)" />
            <MetricCard label="Losses" value={result.losing_trades || 0} color="var(--loss)" />
            <MetricCard label="Profit Factor" value={(result.profit_factor || 0).toFixed(2)}
              color={(result.profit_factor || 0) > 1 ? 'var(--profit)' : 'var(--loss)'} />
            <MetricCard label="Avg Holding" value={`${(result.avg_holding_days || 0).toFixed(0)}d`} />
          </div>

          {/* Equity Curve (Simple bar representation) */}
          {result.equity_curve?.length > 0 && (
            <div className="glass-card p-6">
              <h3 className="font-semibold mb-4 flex items-center gap-2">
                <BarChart3 className="w-5 h-5" style={{ color: 'var(--accent-light)' }} />
                Equity Curve
              </h3>
              <div className="flex items-end gap-[2px] h-48">
                {result.equity_curve.map((point: any, i: number) => {
                  const min = Math.min(...result.equity_curve.map((p: any) => p.value));
                  const max = Math.max(...result.equity_curve.map((p: any) => p.value));
                  const range = max - min || 1;
                  const height = ((point.value - min) / range) * 100;
                  const isProfit = point.value >= 300000;
                  return (
                    <div
                      key={i}
                      className="flex-1 rounded-t-sm transition-all"
                      style={{
                        height: `${Math.max(height, 2)}%`,
                        background: isProfit ? 'var(--profit)' : 'var(--loss)',
                        opacity: 0.7,
                      }}
                    />
                  );
                })}
              </div>
              <div className="flex justify-between mt-2">
                <span className="text-xs mono" style={{ color: 'var(--text-muted)' }}>
                  {result.start_date}
                </span>
                <span className="text-xs mono" style={{ color: 'var(--text-muted)' }}>
                  {result.end_date}
                </span>
              </div>
            </div>
          )}

          {/* Trade List */}
          {result.trades?.length > 0 && (
            <div className="glass-card overflow-hidden">
              <div className="px-6 py-4" style={{ borderBottom: '1px solid var(--border)' }}>
                <h3 className="font-semibold">Trade History (Last {result.trades.length})</h3>
              </div>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Entry Date</th>
                    <th>Exit Date</th>
                    <th>Entry</th>
                    <th>Exit</th>
                    <th>Qty</th>
                    <th>P&L</th>
                    <th>P&L %</th>
                    <th>Exit Reason</th>
                    <th>Days</th>
                  </tr>
                </thead>
                <tbody>
                  {result.trades.map((t: any, i: number) => (
                    <tr key={i}>
                      <td className="mono text-xs">{t.entry_date}</td>
                      <td className="mono text-xs">{t.exit_date}</td>
                      <td className="mono">₹{t.entry_price}</td>
                      <td className="mono">₹{t.exit_price}</td>
                      <td className="mono">{t.quantity}</td>
                      <td className={`mono font-bold ${t.pnl >= 0 ? 'profit-text' : 'loss-text'}`}>
                        {t.pnl >= 0 ? '+' : ''}₹{t.pnl?.toLocaleString('en-IN')}
                      </td>
                      <td>
                        <span className={`badge ${t.pnl_pct >= 0 ? 'badge-profit' : 'badge-loss'}`}>
                          {t.pnl_pct >= 0 ? '+' : ''}{t.pnl_pct}%
                        </span>
                      </td>
                      <td><span className="badge badge-info text-[10px]">{t.exit_reason}</span></td>
                      <td className="mono">{t.holding_days}d</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {result?.error && (
        <div className="glass-card p-6 text-center" style={{ borderColor: 'var(--loss)' }}>
          <p className="loss-text font-semibold">{result.error}</p>
        </div>
      )}
    </div>
  );
}

function MetricCard({ label, value, subtitle, color }: any) {
  return (
    <div className="glass-card p-4 text-center">
      <p className="text-[10px] uppercase" style={{ color: 'var(--text-muted)' }}>{label}</p>
      <p className="text-xl font-bold mono" style={{ color: color || 'var(--text-primary)' }}>{value}</p>
      {subtitle && <p className="text-xs mono" style={{ color }}>{subtitle}</p>}
    </div>
  );
}
