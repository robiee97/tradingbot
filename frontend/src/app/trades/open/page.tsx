'use client';

import { useEffect, useState } from 'react';
import { tradeAPI } from '@/lib/api';
import { ArrowUpDown, RefreshCw, XCircle, TrendingUp, TrendingDown } from 'lucide-react';

export default function OpenTradesPage() {
  const [positions, setPositions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [closing, setClosing] = useState<number | null>(null);

  useEffect(() => { loadData(); }, []);

  async function loadData() {
    setLoading(true);
    try {
      const data = await tradeAPI.getOpenPositions();
      setPositions(data.positions || []);
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  async function closePosition(id: number) {
    setClosing(id);
    try {
      await tradeAPI.closePosition(id);
      await loadData();
    } catch (e) { console.error(e); }
    setClosing(null);
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Open Trades</h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            {positions.length} active positions
          </p>
        </div>
        <button onClick={loadData} disabled={loading} className="btn-primary">
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      {positions.length === 0 ? (
        <div className="glass-card p-12 text-center">
          <ArrowUpDown className="w-12 h-12 mx-auto mb-3" style={{ color: 'var(--text-muted)' }} />
          <p className="text-lg font-semibold mb-1">No Open Positions</p>
          <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>
            Go to Top Trades and execute a paper trade to get started.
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
                <th>Current</th>
                <th>Stop Loss</th>
                <th>Target</th>
                <th>Qty</th>
                <th>Invested</th>
                <th>P&L</th>
                <th>P&L %</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {positions.map((pos: any) => (
                <tr key={pos.id}>
                  <td>
                    <div className="flex items-center gap-2">
                      <span className="font-bold">{pos.symbol}</span>
                      <span className="badge badge-info text-[10px]">{pos.sector}</span>
                    </div>
                  </td>
                  <td>
                    <span className={`badge ${pos.direction === 'BUY' ? 'badge-profit' : 'badge-loss'}`}>
                      {pos.direction}
                    </span>
                  </td>
                  <td className="mono font-medium">₹{pos.entry_price?.toLocaleString('en-IN')}</td>
                  <td className="mono font-medium">₹{pos.current_price?.toLocaleString('en-IN')}</td>
                  <td className="mono loss-text">₹{pos.stop_loss?.toLocaleString('en-IN')}</td>
                  <td className="mono profit-text">₹{pos.target_1?.toLocaleString('en-IN')}</td>
                  <td className="mono">{pos.quantity}</td>
                  <td className="mono">₹{pos.invested_amount?.toLocaleString('en-IN')}</td>
                  <td className={`mono font-bold ${(pos.pnl || 0) >= 0 ? 'profit-text' : 'loss-text'}`}>
                    {(pos.pnl || 0) >= 0 ? '+' : ''}₹{(pos.pnl || 0).toLocaleString('en-IN')}
                  </td>
                  <td>
                    <span className={`badge ${(pos.pnl_pct || 0) >= 0 ? 'badge-profit' : 'badge-loss'}`}>
                      {(pos.pnl_pct || 0) >= 0 ? '+' : ''}{(pos.pnl_pct || 0).toFixed(2)}%
                    </span>
                  </td>
                  <td>
                    <button
                      onClick={() => closePosition(pos.id)}
                      disabled={closing === pos.id}
                      className="btn-loss text-xs px-3 py-1.5"
                    >
                      <XCircle className="w-3 h-3 inline mr-1" />
                      Close
                    </button>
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
