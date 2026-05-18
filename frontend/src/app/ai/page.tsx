'use client';

import { useEffect, useState } from 'react';
import { marketAPI, tradeAPI } from '@/lib/api';
import { Brain, TrendingUp, TrendingDown, Activity, Zap, RefreshCw, BarChart3 } from 'lucide-react';

export default function AIPage() {
  const [regime, setRegime] = useState<any>(null);
  const [signals, setSignals] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { loadData(); }, []);

  async function loadData() {
    setLoading(true);
    try {
      const [regimeData, signalData] = await Promise.allSettled([
        marketAPI.getRegime(),
        tradeAPI.getHistory(),
      ]);
      if (regimeData.status === 'fulfilled') setRegime(regimeData.value);
      if (signalData.status === 'fulfilled') setSignals(signalData.value.signals || []);
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  const regimeIcons: Record<string, any> = {
    bullish: TrendingUp, bearish: TrendingDown,
    sideways: Activity, volatile: Zap, neutral: BarChart3,
  };
  const regimeColors: Record<string, string> = {
    bullish: 'var(--profit)', bearish: 'var(--loss)',
    sideways: 'var(--warning)', volatile: 'var(--loss)', neutral: 'var(--text-secondary)',
  };

  const currentRegime = regime?.current?.regime || 'neutral';
  const RegimeIcon = regimeIcons[currentRegime] || BarChart3;

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">AI Predictions</h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            Market regime detection & AI model insights
          </p>
        </div>
        <button onClick={loadData} disabled={loading} className="btn-primary">
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} /> Refresh
        </button>
      </div>

      {/* Current Regime */}
      <div className="glass-card p-8 animate-pulse-glow">
        <div className="flex items-center gap-6">
          <div className="w-20 h-20 rounded-2xl flex items-center justify-center"
            style={{ background: `${regimeColors[currentRegime]}20` }}>
            <RegimeIcon className="w-10 h-10" style={{ color: regimeColors[currentRegime] }} />
          </div>
          <div>
            <p className="text-xs uppercase tracking-wider" style={{ color: 'var(--text-muted)' }}>
              AI Market Regime Detection
            </p>
            <h2 className="text-4xl font-bold capitalize" style={{ color: regimeColors[currentRegime] }}>
              {currentRegime}
            </h2>
            <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
              NIFTY: ₹{regime?.current?.nifty_price?.toLocaleString('en-IN') || '—'} •
              VIX: {regime?.current?.india_vix?.toFixed(1) || '—'}
            </p>
          </div>
        </div>
      </div>

      {/* Strategy Recommendations by Regime */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          {
            regime: 'Bullish', strategy: 'Momentum + Breakout',
            desc: 'Ride strong trends. Buy breakouts with volume. Trail stops aggressively.',
            icon: TrendingUp, color: 'var(--profit)'
          },
          {
            regime: 'Bearish', strategy: 'Defensive + Short-term',
            desc: 'Shift to ETFs & hedging. Only mean-reversion plays. Tight stops.',
            icon: TrendingDown, color: 'var(--loss)'
          },
          {
            regime: 'Sideways', strategy: 'Range Trading',
            desc: 'Buy at support, sell at resistance. Smaller position sizes. Options selling.',
            icon: Activity, color: 'var(--warning)'
          },
          {
            regime: 'Volatile', strategy: 'Reduced Exposure',
            desc: 'Halve position sizes. Widen stops using ATR. Focus on quality only.',
            icon: Zap, color: 'var(--loss)'
          },
        ].map((item, i) => (
          <div key={i} className="glass-card p-5" style={{
            borderColor: currentRegime === item.regime.toLowerCase() ? item.color : undefined,
            borderWidth: currentRegime === item.regime.toLowerCase() ? '2px' : undefined,
          }}>
            <div className="flex items-center gap-2 mb-3">
              <item.icon className="w-5 h-5" style={{ color: item.color }} />
              <h3 className="font-bold" style={{ color: item.color }}>{item.regime}</h3>
              {currentRegime === item.regime.toLowerCase() && (
                <span className="badge badge-accent ml-auto">ACTIVE</span>
              )}
            </div>
            <p className="text-sm font-semibold mb-1">{item.strategy}</p>
            <p className="text-xs" style={{ color: 'var(--text-muted)' }}>{item.desc}</p>
          </div>
        ))}
      </div>

      {/* Regime History */}
      {regime?.history?.length > 0 && (
        <div className="glass-card p-6">
          <h3 className="font-semibold mb-4">Regime History</h3>
          <div className="flex items-center gap-1 h-12 overflow-hidden">
            {regime.history.slice(0, 30).reverse().map((r: any, i: number) => (
              <div
                key={i}
                className="flex-1 h-full rounded-sm"
                style={{ background: regimeColors[r.regime] || 'var(--text-muted)', opacity: 0.7 }}
                title={`${r.regime} - ${r.detected_at}`}
              />
            ))}
          </div>
          <div className="flex gap-4 mt-3">
            {['bullish', 'bearish', 'sideways', 'volatile'].map(r => (
              <div key={r} className="flex items-center gap-2">
                <div className="w-3 h-3 rounded-sm" style={{ background: regimeColors[r] }} />
                <span className="text-xs capitalize" style={{ color: 'var(--text-muted)' }}>{r}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recent Signal History */}
      {signals.length > 0 && (
        <div className="glass-card p-6">
          <h3 className="font-semibold mb-4">Signal History</h3>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
            {signals.slice(0, 10).map((s: any, i: number) => (
              <div key={i} className="p-3 rounded-xl" style={{ background: 'var(--bg-primary)' }}>
                <div className="flex items-center justify-between mb-1">
                  <span className="font-bold text-sm">{s.symbol}</span>
                  <span className={`badge text-[10px] ${s.direction === 'BUY' ? 'badge-profit' : 'badge-loss'}`}>
                    {s.direction}
                  </span>
                </div>
                <p className="text-xs mono" style={{ color: 'var(--text-muted)' }}>
                  Score: {s.ai_score?.toFixed(0)} | Conf: {s.confidence?.toFixed(0)}%
                </p>
                <p className="text-[10px] mt-1" style={{ color: 'var(--text-muted)' }}>
                  {s.status} • {s.created_at ? new Date(s.created_at).toLocaleDateString() : ''}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
