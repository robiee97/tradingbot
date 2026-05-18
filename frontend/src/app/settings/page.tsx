'use client';

import { useState } from 'react';
import { useThemeStore } from '@/stores';
import { Settings, Sun, Moon, IndianRupee, Shield, Bell, Save, CheckCircle2 } from 'lucide-react';

export default function SettingsPage() {
  const { theme, toggleTheme } = useThemeStore();
  const [capital, setCapital] = useState('300000');
  const [riskPerTrade, setRiskPerTrade] = useState('2.0');
  const [maxPositions, setMaxPositions] = useState('10');
  const [sectorLimit, setSectorLimit] = useState('30');
  const [mode, setMode] = useState('paper');
  const [saved, setSaved] = useState(false);

  function handleSave() {
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  }

  return (
    <div className="space-y-6 animate-fade-in max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold">Settings</h1>
        <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
          Configure trading parameters and preferences
        </p>
      </div>

      {/* Theme */}
      <div className="glass-card p-6">
        <h3 className="font-semibold mb-4 flex items-center gap-2">
          {theme === 'dark' ? <Moon className="w-5 h-5" /> : <Sun className="w-5 h-5" />}
          Appearance
        </h3>
        <div className="flex gap-3">
          <button
            onClick={() => { if (theme !== 'dark') toggleTheme(); }}
            className="flex-1 p-4 rounded-xl text-center transition-all"
            style={{
              background: theme === 'dark' ? 'var(--accent-glow)' : 'var(--bg-primary)',
              border: `2px solid ${theme === 'dark' ? 'var(--accent)' : 'var(--border)'}`,
              cursor: 'pointer',
            }}
          >
            <Moon className="w-6 h-6 mx-auto mb-2" />
            <span className="font-medium text-sm">Dark Mode</span>
          </button>
          <button
            onClick={() => { if (theme !== 'light') toggleTheme(); }}
            className="flex-1 p-4 rounded-xl text-center transition-all"
            style={{
              background: theme === 'light' ? 'var(--accent-glow)' : 'var(--bg-primary)',
              border: `2px solid ${theme === 'light' ? 'var(--accent)' : 'var(--border)'}`,
              cursor: 'pointer',
            }}
          >
            <Sun className="w-6 h-6 mx-auto mb-2" />
            <span className="font-medium text-sm">Light Mode</span>
          </button>
        </div>
      </div>

      {/* Trading Mode */}
      <div className="glass-card p-6">
        <h3 className="font-semibold mb-4 flex items-center gap-2">
          <Shield className="w-5 h-5" style={{ color: 'var(--warning)' }} />
          Trading Mode
        </h3>
        <div className="flex gap-3">
          <button
            onClick={() => setMode('paper')}
            className="flex-1 p-4 rounded-xl text-center transition-all"
            style={{
              background: mode === 'paper' ? 'var(--profit-bg)' : 'var(--bg-primary)',
              border: `2px solid ${mode === 'paper' ? 'var(--profit)' : 'var(--border)'}`,
              cursor: 'pointer',
            }}
          >
            <span className="font-bold text-sm profit-text">📝 Paper Trading</span>
            <p className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>
              Simulated trades, no real money
            </p>
          </button>
          <button
            onClick={() => {}}
            className="flex-1 p-4 rounded-xl text-center opacity-50"
            style={{
              background: 'var(--bg-primary)',
              border: '2px solid var(--border)',
              cursor: 'not-allowed',
            }}
          >
            <span className="font-bold text-sm">🔴 Live Trading</span>
            <p className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>
              Requires broker API (coming soon)
            </p>
          </button>
        </div>
      </div>

      {/* Capital & Risk */}
      <div className="glass-card p-6">
        <h3 className="font-semibold mb-4 flex items-center gap-2">
          <IndianRupee className="w-5 h-5" style={{ color: 'var(--accent-light)' }} />
          Capital & Risk Parameters
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <InputField label="Initial Capital (₹)" value={capital} onChange={setCapital} />
          <InputField label="Risk Per Trade (%)" value={riskPerTrade} onChange={setRiskPerTrade} />
          <InputField label="Max Positions" value={maxPositions} onChange={setMaxPositions} />
          <InputField label="Max Sector Exposure (%)" value={sectorLimit} onChange={setSectorLimit} />
        </div>
      </div>

      {/* Notifications */}
      <div className="glass-card p-6">
        <h3 className="font-semibold mb-4 flex items-center gap-2">
          <Bell className="w-5 h-5" style={{ color: 'var(--warning)' }} />
          Notifications
        </h3>
        <div className="space-y-3">
          {[
            { label: 'New Trade Signals', desc: 'Get notified when top 5 signals are generated', enabled: true },
            { label: 'Stop Loss Alerts', desc: 'Alert when a position hits stop loss', enabled: true },
            { label: 'Target Hit', desc: 'Notify when target price is reached', enabled: true },
            { label: 'Market Regime Change', desc: 'Alert on regime shift (bullish → bearish)', enabled: false },
          ].map((item, i) => (
            <div key={i} className="flex items-center justify-between p-3 rounded-xl"
              style={{ background: 'var(--bg-primary)' }}>
              <div>
                <p className="text-sm font-medium">{item.label}</p>
                <p className="text-xs" style={{ color: 'var(--text-muted)' }}>{item.desc}</p>
              </div>
              <div
                className="w-10 h-6 rounded-full transition-all cursor-pointer"
                style={{
                  background: item.enabled ? 'var(--profit)' : 'var(--bg-card)',
                  border: '2px solid var(--border)',
                }}
              >
                <div className="w-4 h-4 rounded-full transition-all mt-[2px]"
                  style={{
                    background: 'white',
                    marginLeft: item.enabled ? '18px' : '2px',
                  }} />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Save */}
      <button onClick={handleSave} className="btn-primary w-full py-3 justify-center">
        {saved ? <CheckCircle2 className="w-5 h-5" /> : <Save className="w-5 h-5" />}
        {saved ? 'Settings Saved!' : 'Save Settings'}
      </button>

      {/* Disclaimer */}
      <div className="p-4 rounded-xl" style={{ background: 'var(--warning-bg)' }}>
        <p className="text-xs text-center" style={{ color: 'var(--text-secondary)' }}>
          ⚠️ This platform is for educational purposes only and does not constitute financial advice.
          All trades are simulated in paper trading mode. Past performance does not guarantee future results.
          Leverage limits are configurable. No guaranteed profit claims are made.
        </p>
      </div>
    </div>
  );
}

function InputField({ label, value, onChange }: any) {
  return (
    <div>
      <label className="text-xs font-medium uppercase mb-2 block" style={{ color: 'var(--text-muted)' }}>
        {label}
      </label>
      <input
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full p-3 rounded-lg mono"
        style={{
          background: 'var(--bg-primary)',
          color: 'var(--text-primary)',
          border: '1px solid var(--border)',
          fontSize: '0.9rem',
          outline: 'none',
        }}
      />
    </div>
  );
}
