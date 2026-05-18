'use client';

import { useEffect, useState } from 'react';
import { marketAPI } from '@/lib/api';
import { PieChart, RefreshCw, TrendingUp, TrendingDown, Minus } from 'lucide-react';

export default function SectorsPage() {
  const [sectors, setSectors] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { loadData(); }, []);

  async function loadData() {
    setLoading(true);
    try {
      const data = await marketAPI.getSectors();
      setSectors(data.sectors || []);
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Sector Strength Map</h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            Relative strength of NSE sectors (1-month performance)
          </p>
        </div>
        <button onClick={loadData} disabled={loading} className="btn-primary">
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} /> Refresh
        </button>
      </div>

      {sectors.length === 0 && !loading && (
        <div className="glass-card p-12 text-center">
          <PieChart className="w-12 h-12 mx-auto mb-3" style={{ color: 'var(--text-muted)' }} />
          <p className="text-lg font-semibold">Start the backend to analyze sectors</p>
        </div>
      )}

      {/* Heatmap Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        {sectors.map((sector: any, i: number) => {
          const change = sector.avg_change_1m || 0;
          const isPositive = change > 0;
          const intensity = Math.min(Math.abs(change) / 10, 1);
          const bg = isPositive
            ? `rgba(16, 185, 129, ${0.1 + intensity * 0.3})`
            : `rgba(239, 68, 68, ${0.1 + intensity * 0.3})`;
          const color = isPositive ? 'var(--profit)' : change < -1 ? 'var(--loss)' : 'var(--warning)';

          return (
            <div
              key={i}
              className="glass-card p-5 transition-all hover:scale-[1.02]"
              style={{ background: bg, animationDelay: `${i * 0.05}s` }}
            >
              <div className="flex items-center justify-between mb-2">
                <h3 className="font-bold text-sm">{sector.sector}</h3>
                {isPositive ? (
                  <TrendingUp className="w-4 h-4" style={{ color }} />
                ) : change < -1 ? (
                  <TrendingDown className="w-4 h-4" style={{ color }} />
                ) : (
                  <Minus className="w-4 h-4" style={{ color }} />
                )}
              </div>
              <p className="text-2xl font-bold mono" style={{ color }}>
                {change >= 0 ? '+' : ''}{change.toFixed(1)}%
              </p>
              <div className="flex items-center justify-between mt-2">
                <span className="text-[10px]" style={{ color: 'var(--text-muted)' }}>
                  {sector.num_stocks} stocks
                </span>
                <span className={`badge text-[10px] ${
                  sector.strength === 'Strong' ? 'badge-profit' :
                  sector.strength === 'Weak' ? 'badge-loss' : 'badge-warning'
                }`}>
                  {sector.strength}
                </span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Strategy Note */}
      <div className="glass-card p-6">
        <h3 className="font-semibold mb-3">📊 Sector Rotation Strategy</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 rounded-xl" style={{ background: 'var(--profit-bg)' }}>
            <p className="text-sm font-semibold profit-text mb-1">🟢 Strong Sectors</p>
            <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              Focus swing trades here. Higher probability of follow-through.
              Look for pullback entries in leading stocks.
            </p>
          </div>
          <div className="p-4 rounded-xl" style={{ background: 'var(--warning-bg)' }}>
            <p className="text-sm font-semibold warning-text mb-1">🟡 Neutral Sectors</p>
            <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              Wait for directional clarity. Range trading opportunities.
              Watch for breakout signals.
            </p>
          </div>
          <div className="p-4 rounded-xl" style={{ background: 'var(--loss-bg)' }}>
            <p className="text-sm font-semibold loss-text mb-1">🔴 Weak Sectors</p>
            <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              Avoid or consider short setups. Mean-reversion plays for oversold bounces.
              Reduce exposure.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
