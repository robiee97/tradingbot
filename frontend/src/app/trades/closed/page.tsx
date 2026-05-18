'use client';

import { useEffect, useState } from 'react';
import { tradeAPI } from '@/lib/api';
import { History, RefreshCw, TrendingUp, TrendingDown, Trophy, XCircle } from 'lucide-react';

export default function ClosedTradesPage() {
  const [positions, setPositions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { loadData(); }, []);

  async function loadData() {
    setLoading(true);
    try {
      const data = await tradeAPI.getClosedPositions();
      setPositions(data.positions || []);
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  const wins = positions.filter(p => (p.pnl || 0) > 0);
  const losses = positions.filter(p => (p.pnl || 0) <= 0);
  const totalPnl = positions.reduce((sum, p) => sum + (p.pnl || 0), 0);

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Trade Journal</h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            {positions.length} closed trades
          </p>
        </div>
        <button onClick={loadData} disabled={loading} className="btn-primary">
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} /> Refresh
        </button>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        <div className="glass-card p-4 text-center">
          <p className="text-[10px] uppercase" style={{ color: 'var(--text-muted)' }}>Total Trades</p>
          <p className="text-2xl font-bold mono">{positions.length}</p>
        </div>
        <div className="glass-card p-4 text-center">
          <p className="text-[10px] uppercase" style={{ color: 'var(--text-muted)' }}>Wins</p>
          <p className="text-2xl font-bold mono profit-text">{wins.length}</p>
        </div>
        <div className="glass-card p-4 text-center">
          <p className="text-[10px] uppercase" style={{ color: 'var(--text-muted)' }}>Losses</p>
          <p className="text-2xl font-bold mono loss-text">{losses.length}</p>
        </div>
        <div className="glass-card p-4 text-center">
          <p className="text-[10px] uppercase" style={{ color: 'var(--text-muted)' }}>Win Rate</p>
          <p className="text-2xl font-bold mono profit-text">
            {positions.length > 0 ? ((wins.length / positions.length) * 100).toFixed(0) : 0}%
          </p>
        </div>
        <div className="glass-card p-4 text-center">
          <p className="text-[10px] uppercase" style={{ color: 'var(--text-muted)' }}>Net P&L</p>
          <p className={`text-2xl font-bold mono ${totalPnl >= 0 ? 'profit-text' : 'loss-text'}`}>
            {totalPnl >= 0 ? '+' : ''}₹{totalPnl.toLocaleString('en-IN')}
          </p>
        </div>
      </div>

      {positions.length === 0 ? (
        <div className="glass-card p-12 text-center">
          <History className="w-12 h-12 mx-auto mb-3" style={{ color: 'var(--text-muted)' }} />
          <p className="text-lg font-semibold">No Closed Trades Yet</p>
          <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>
            Close your open positions to see them here.
          </p>
        </div>
      ) : (
        <div className="glass-card overflow-hidden">
          <table className="data-table">
            <thead>
              <tr>
                <th>Symbol</th>
                <th>Direction</th>
                <th>Entry</th>
                <th>Exit</th>
                <th>Qty</th>
                <th>P&L</th>
                <th>P&L %</th>
                <th>Exit Reason</th>
                <th>Opened</th>
                <th>Closed</th>
              </tr>
            </thead>
            <tbody>
              {positions.map((pos: any) => (
                <tr key={pos.id}>
                  <td className="font-bold">{pos.symbol}</td>
                  <td>
                    <span className={`badge ${pos.direction === 'BUY' ? 'badge-profit' : 'badge-loss'}`}>
                      {pos.direction}
                    </span>
                  </td>
                  <td className="mono">₹{pos.entry_price?.toLocaleString('en-IN')}</td>
                  <td className="mono">₹{pos.exit_price?.toLocaleString('en-IN')}</td>
                  <td className="mono">{pos.quantity}</td>
                  <td className={`mono font-bold ${(pos.pnl || 0) >= 0 ? 'profit-text' : 'loss-text'}`}>
                    {(pos.pnl || 0) >= 0 ? '+' : ''}₹{(pos.pnl || 0).toLocaleString('en-IN')}
                  </td>
                  <td>
                    <span className={`badge ${(pos.pnl_pct || 0) >= 0 ? 'badge-profit' : 'badge-loss'}`}>
                      {(pos.pnl_pct || 0) >= 0 ? '+' : ''}{(pos.pnl_pct || 0).toFixed(2)}%
                    </span>
                  </td>
                  <td>
                    <span className="badge badge-info text-[10px]">{pos.exit_reason}</span>
                  </td>
                  <td className="text-xs" style={{ color: 'var(--text-muted)' }}>
                    {pos.opened_at ? new Date(pos.opened_at).toLocaleDateString() : '—'}
                  </td>
                  <td className="text-xs" style={{ color: 'var(--text-muted)' }}>
                    {pos.closed_at ? new Date(pos.closed_at).toLocaleDateString() : '—'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
