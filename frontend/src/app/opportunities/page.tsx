'use client';

import { useState } from 'react';
import { tradeAPI } from '@/lib/api';
import {
  TrendingUp, RefreshCw, Crosshair, Target,
  ShieldAlert, Clock, Percent, ArrowUpRight,
  CheckCircle2, Loader2, BarChart3, Zap
} from 'lucide-react';

export default function OpportunitiesPage() {
  const [signals, setSignals] = useState<any[]>([]);
  const [scanning, setScanning] = useState(false);
  const [executing, setExecuting] = useState<number | null>(null);
  const [lastScan, setLastScan] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function runScan() {
    setScanning(true);
    setError(null);
    try {
      const result = await tradeAPI.runScan();
      setSignals(result.signals || []);
      setLastScan(new Date().toLocaleTimeString());
      if (!result.signals || result.signals.length === 0) {
        setError('Scan completed but found no qualifying opportunities. Markets may be closed or all stocks are filtered out by risk criteria.');
      }
    } catch (e: any) {
      console.error('Scan failed:', e);
      setError(e.message || 'Failed to connect to backend. Make sure the server is running on port 8000.');
    }
    setScanning(false);
  }

  async function executeTrade(signalId: number) {
    setExecuting(signalId);
    try {
      await tradeAPI.executeTrade(signalId);
      // Refresh signals
      const result = await tradeAPI.getTop5();
      setSignals(result.signals || []);
    } catch (e: any) {
      console.error('Execute failed:', e);
    }
    setExecuting(null);
  }

  function getScoreColor(score: number) {
    if (score >= 70) return 'var(--profit)';
    if (score >= 50) return 'var(--warning)';
    return 'var(--loss)';
  }

  function getScoreClass(score: number) {
    if (score >= 70) return 'score-high';
    if (score >= 50) return 'score-medium';
    return 'score-low';
  }

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'var(--text-primary)' }}>
            Top Swing Opportunities
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            AI-ranked trades • NSE F&O Stocks & ETFs
            {lastScan && ` • Last scan: ${lastScan}`}
          </p>
        </div>
        <button onClick={runScan} disabled={scanning} className="btn-primary">
          {scanning ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <RefreshCw className="w-4 h-4" />
          )}
          {scanning ? 'Scanning NSE...' : 'Scan Markets'}
        </button>
      </div>

      {/* Scanning state */}
      {scanning && (
        <div className="glass-card p-8 text-center animate-pulse-glow">
          <Loader2 className="w-10 h-10 animate-spin mx-auto mb-3" style={{ color: 'var(--accent-light)' }} />
          <p className="font-semibold" style={{ color: 'var(--text-primary)' }}>
            Scanning 30 NSE F&O Stocks...
          </p>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            Fetching live data, running technical analysis, AI scoring, and risk calculations. This takes ~10 seconds.
          </p>
        </div>
      )}

      {/* Error State */}
      {error && !scanning && (
        <div className="glass-card p-6 flex items-center gap-4" style={{ borderColor: 'var(--loss)', borderWidth: '1px' }}>
          <ShieldAlert className="w-8 h-8 flex-shrink-0" style={{ color: 'var(--loss)' }} />
          <div className="flex-1">
            <p className="font-semibold" style={{ color: 'var(--loss)' }}>Scan Issue</p>
            <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>{error}</p>
          </div>
          <button onClick={runScan} className="btn-primary flex-shrink-0">Retry</button>
        </div>
      )}

      {/* Empty State */}
      {!scanning && !error && signals.length === 0 && (
        <div className="glass-card p-12 text-center">
          <BarChart3 className="w-16 h-16 mx-auto mb-4" style={{ color: 'var(--text-muted)' }} />
          <h3 className="text-xl font-bold mb-2" style={{ color: 'var(--text-primary)' }}>
            Ready to Scan Markets
          </h3>
          <p className="mb-6" style={{ color: 'var(--text-secondary)' }}>
            Click &quot;Scan Markets&quot; to analyze 80+ NSE F&O stocks and find the top 5 swing trading opportunities
          </p>
          <button onClick={runScan} className="btn-primary text-lg px-8 py-3">
            <Zap className="w-5 h-5" />
            Start AI Scan
          </button>
        </div>
      )}

      {/* Signal Cards */}
      {signals.length > 0 && (
        <div className="space-y-4">
          {signals.map((signal: any, index: number) => (
            <div
              key={signal.id || index}
              className="glass-card overflow-hidden animate-slide-in"
              style={{ animationDelay: `${index * 0.1}s` }}
            >
              {/* Card Header */}
              <div
                className="flex items-center justify-between px-6 py-4"
                style={{ borderBottom: '1px solid var(--border)' }}
              >
                <div className="flex items-center gap-4">
                  <div
                    className="flex items-center justify-center w-10 h-10 rounded-xl font-bold text-lg"
                    style={{ background: 'var(--accent-glow)', color: 'var(--accent-light)' }}
                  >
                    #{index + 1}
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <h3 className="text-xl font-bold">{signal.symbol}</h3>
                      <span className={`badge ${signal.direction === 'BUY' ? 'badge-profit' : 'badge-loss'}`}>
                        {signal.direction}
                      </span>
                      <span className="badge badge-info">{signal.asset_type || 'Stock'}</span>
                      <span className="badge badge-accent">{signal.sector}</span>
                    </div>
                    <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
                      Risk: {signal.risk_level} • Hold: {signal.expected_holding_days} days
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-4">
                  <div
                    className={`score-gauge ${getScoreClass(signal.ai_score || signal.confidence || 0)}`}
                    style={{ '--score-pct': `${signal.ai_score || signal.confidence || 0}%` } as any}
                  >
                    <span>{Math.round(signal.ai_score || signal.confidence || 0)}</span>
                  </div>
                  {signal.id && signal.status === 'active' && (
                    <button
                      onClick={() => executeTrade(signal.id)}
                      disabled={executing === signal.id}
                      className="btn-profit"
                    >
                      {executing === signal.id ? (
                        <Loader2 className="w-4 h-4 animate-spin inline mr-1" />
                      ) : (
                        <CheckCircle2 className="w-4 h-4 inline mr-1" />
                      )}
                      Paper Trade
                    </button>
                  )}
                </div>
              </div>

              {/* Card Body */}
              <div className="px-6 py-4">
                <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-4 mb-4">
                  <MetricCard icon={Crosshair} label="Entry" value={`₹${signal.entry_price?.toLocaleString('en-IN')}`} />
                  <MetricCard icon={ShieldAlert} label="Stop Loss" value={`₹${signal.stop_loss?.toLocaleString('en-IN')}`} color="var(--loss)" />
                  <MetricCard icon={Target} label="Target 1" value={`₹${signal.target_1?.toLocaleString('en-IN')}`} color="var(--profit)" />
                  <MetricCard icon={Target} label="Target 2" value={`₹${signal.target_2?.toLocaleString('en-IN')}`} color="var(--profit)" />
                  <MetricCard icon={ArrowUpRight} label="Risk:Reward" value={`${signal.risk_reward}x`} color="var(--accent-light)" />
                  <MetricCard icon={Percent} label="Allocation" value={`${signal.capital_allocation_pct?.toFixed(1)}%`} />
                  <MetricCard icon={Clock} label="Quantity" value={`${signal.quantity} shares`} />
                </div>

                {/* Confidence Bars */}
                <div className="grid grid-cols-5 gap-3 mb-4">
                  <ConfBar label="Technical" value={signal.technical_score || signal.trend_score || 50} />
                  <ConfBar label="Momentum" value={signal.momentum_score || 50} />
                  <ConfBar label="Volume" value={signal.volume_score || 50} />
                  <ConfBar label="Rel. Strength" value={signal.relative_strength_score || 50} />
                  <ConfBar label="Confidence" value={signal.confidence || 50} />
                </div>

                {/* Thesis */}
                <div className="p-4 rounded-xl" style={{ background: 'var(--bg-primary)' }}>
                  <p className="text-xs font-semibold uppercase tracking-wider mb-1" style={{ color: 'var(--accent-light)' }}>
                    📝 Trade Thesis
                  </p>
                  <p className="text-sm leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
                    {signal.thesis}
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function MetricCard({ icon: Icon, label, value, color }: any) {
  return (
    <div className="text-center p-2 rounded-lg" style={{ background: 'var(--bg-primary)' }}>
      <Icon className="w-4 h-4 mx-auto mb-1" style={{ color: color || 'var(--text-muted)' }} />
      <p className="text-[10px] uppercase" style={{ color: 'var(--text-muted)' }}>{label}</p>
      <p className="text-sm font-bold mono" style={{ color: color || 'var(--text-primary)' }}>{value}</p>
    </div>
  );
}

function ConfBar({ label, value }: { label: string; value: number }) {
  const color = value >= 70 ? 'var(--profit)' : value >= 50 ? 'var(--warning)' : 'var(--loss)';
  return (
    <div>
      <div className="flex items-center justify-between mb-1">
        <span className="text-[10px]" style={{ color: 'var(--text-muted)' }}>{label}</span>
        <span className="text-[10px] font-bold mono" style={{ color }}>{Math.round(value)}</span>
      </div>
      <div className="h-1.5 rounded-full" style={{ background: 'var(--bg-primary)' }}>
        <div
          className="h-full rounded-full transition-all duration-1000"
          style={{ width: `${value}%`, background: color }}
        />
      </div>
    </div>
  );
}
