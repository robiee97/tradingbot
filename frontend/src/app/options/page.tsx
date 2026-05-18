'use client';

import { Grid3X3, AlertTriangle } from 'lucide-react';

export default function OptionsPage() {
  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold">Options Heatmap</h1>
        <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
          Open Interest analysis for NSE F&O contracts
        </p>
      </div>

      <div className="glass-card p-6">
        <h3 className="font-semibold mb-4">📊 Key OI Metrics</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-5 rounded-xl text-center" style={{ background: 'var(--bg-primary)' }}>
            <p className="text-xs uppercase" style={{ color: 'var(--text-muted)' }}>NIFTY PCR</p>
            <p className="text-3xl font-bold mono" style={{ color: 'var(--accent-light)' }}>1.24</p>
            <p className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>Put-Call Ratio</p>
            <span className="badge badge-profit mt-2">Bullish</span>
          </div>
          <div className="p-5 rounded-xl text-center" style={{ background: 'var(--bg-primary)' }}>
            <p className="text-xs uppercase" style={{ color: 'var(--text-muted)' }}>Max Pain</p>
            <p className="text-3xl font-bold mono" style={{ color: 'var(--warning)' }}>24,500</p>
            <p className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>NIFTY Monthly Expiry</p>
          </div>
          <div className="p-5 rounded-xl text-center" style={{ background: 'var(--bg-primary)' }}>
            <p className="text-xs uppercase" style={{ color: 'var(--text-muted)' }}>OI Change</p>
            <p className="text-3xl font-bold mono profit-text">+2.4L</p>
            <p className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>Net Call OI Addition</p>
          </div>
        </div>
      </div>

      {/* Options Chain Visualization */}
      <div className="glass-card p-6">
        <h3 className="font-semibold mb-4">NIFTY Options Chain — OI Distribution</h3>
        <div className="space-y-2">
          {[
            { strike: 25000, callOI: 45, putOI: 80, callChg: -12, putChg: 25 },
            { strike: 24800, callOI: 55, putOI: 65, callChg: 8, putChg: -5 },
            { strike: 24600, callOI: 70, putOI: 50, callChg: 15, putChg: -10 },
            { strike: 24400, callOI: 85, putOI: 35, callChg: 20, putChg: -8 },
            { strike: 24200, callOI: 60, putOI: 45, callChg: 5, putChg: 12 },
            { strike: 24000, callOI: 40, putOI: 90, callChg: -5, putChg: 30 },
            { strike: 23800, callOI: 25, putOI: 75, callChg: -18, putChg: 15 },
          ].map((row, i) => (
            <div key={i} className="flex items-center gap-2 text-sm">
              {/* Call OI Bar */}
              <div className="flex-1 flex justify-end">
                <div className="h-6 rounded-l" style={{
                  width: `${row.callOI}%`,
                  background: row.callChg > 0
                    ? 'linear-gradient(90deg, transparent, rgba(239, 68, 68, 0.4))'
                    : 'linear-gradient(90deg, transparent, rgba(239, 68, 68, 0.15))',
                }} />
              </div>
              <span className="mono text-xs w-10 text-right loss-text">{row.callOI}L</span>

              {/* Strike Price */}
              <div className="w-20 text-center font-bold mono text-sm px-2 py-1 rounded"
                style={{ background: 'var(--bg-card)' }}>
                {row.strike}
              </div>

              {/* Put OI Bar */}
              <span className="mono text-xs w-10 profit-text">{row.putOI}L</span>
              <div className="flex-1">
                <div className="h-6 rounded-r" style={{
                  width: `${row.putOI}%`,
                  background: row.putChg > 0
                    ? 'linear-gradient(270deg, transparent, rgba(16, 185, 129, 0.4))'
                    : 'linear-gradient(270deg, transparent, rgba(16, 185, 129, 0.15))',
                }} />
              </div>
            </div>
          ))}
        </div>
        <div className="flex justify-center gap-8 mt-4">
          <div className="flex items-center gap-2">
            <div className="w-4 h-2 rounded" style={{ background: 'rgba(239, 68, 68, 0.4)' }} />
            <span className="text-xs" style={{ color: 'var(--text-muted)' }}>Call OI</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-2 rounded" style={{ background: 'rgba(16, 185, 129, 0.4)' }} />
            <span className="text-xs" style={{ color: 'var(--text-muted)' }}>Put OI</span>
          </div>
        </div>
      </div>

      <div className="p-4 rounded-xl" style={{ background: 'var(--info-bg)', border: '1px solid rgba(59,130,246,0.2)' }}>
        <div className="flex items-start gap-2">
          <AlertTriangle className="w-4 h-4 mt-0.5" style={{ color: 'var(--info)' }} />
          <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
            Options data shown is illustrative. Connect a broker API (Zerodha Kite / Angel One) 
            for real-time options chain data with live OI, Greeks, and IV analysis.
          </p>
        </div>
      </div>
    </div>
  );
}
