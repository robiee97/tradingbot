'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useThemeStore } from '@/stores';
import {
  LayoutDashboard, TrendingUp, Briefcase, ArrowUpDown,
  History, Brain, FlaskConical, ShieldAlert, PieChart,
  Grid3X3, Settings, Sun, Moon, Zap, BarChart3
} from 'lucide-react';

const navItems = [
  { href: '/', label: 'Market Overview', icon: LayoutDashboard },
  { href: '/opportunities', label: 'Top Trades', icon: TrendingUp },
  { href: '/portfolio', label: 'Portfolio', icon: Briefcase },
  { href: '/trades/open', label: 'Open Trades', icon: ArrowUpDown },
  { href: '/trades/closed', label: 'Closed Trades', icon: History },
  { href: '/ai', label: 'AI Predictions', icon: Brain },
  { href: '/backtest', label: 'Backtesting', icon: FlaskConical },
  { href: '/risk', label: 'Risk Analytics', icon: ShieldAlert },
  { href: '/sectors', label: 'Sector Strength', icon: PieChart },
  { href: '/options', label: 'Options Heatmap', icon: Grid3X3 },
  { href: '/settings', label: 'Settings', icon: Settings },
];

export default function Sidebar() {
  const pathname = usePathname();
  const { theme, toggleTheme } = useThemeStore();

  return (
    <aside
      className="fixed left-0 top-0 bottom-0 z-40 flex flex-col"
      style={{
        width: '260px',
        background: 'var(--bg-secondary)',
        borderRight: '1px solid var(--border)',
      }}
    >
      {/* Logo */}
      <div className="flex items-center gap-3 p-5 pb-4">
        <div
          className="flex items-center justify-center w-10 h-10 rounded-xl"
          style={{ background: 'var(--gradient-main)' }}
        >
          <Zap className="w-5 h-5 text-white" />
        </div>
        <div>
          <h1 className="text-base font-bold" style={{ color: 'var(--text-primary)' }}>
            SwingAI
          </h1>
          <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
            NSE Trading Platform
          </p>
        </div>
      </div>

      {/* Regime Badge */}
      <div className="px-5 mb-4">
        <div
          className="flex items-center gap-2 px-3 py-2 rounded-lg"
          style={{ background: 'var(--accent-glow)', border: '1px solid var(--border)' }}
        >
          <BarChart3 className="w-4 h-4" style={{ color: 'var(--accent-light)' }} />
          <span className="text-xs font-semibold" style={{ color: 'var(--accent-light)' }}>
            PAPER TRADING MODE
          </span>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 overflow-y-auto">
        <div className="space-y-1">
          {navItems.map((item) => {
            const isActive = pathname === item.href;
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                className="flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all duration-200"
                style={{
                  background: isActive ? 'var(--accent-glow)' : 'transparent',
                  color: isActive ? 'var(--accent-light)' : 'var(--text-secondary)',
                  fontWeight: isActive ? 600 : 400,
                  fontSize: '0.875rem',
                }}
              >
                <Icon className="w-[18px] h-[18px]" />
                {item.label}
                {isActive && (
                  <div
                    className="absolute left-0 w-[3px] h-6 rounded-r-full"
                    style={{ background: 'var(--gradient-main)' }}
                  />
                )}
              </Link>
            );
          })}
        </div>
      </nav>

      {/* Theme Toggle & Footer */}
      <div className="p-4 space-y-3" style={{ borderTop: '1px solid var(--border)' }}>
        <button
          onClick={toggleTheme}
          className="flex items-center gap-3 w-full px-3 py-2 rounded-lg transition-all duration-200"
          style={{
            background: 'var(--bg-card)',
            color: 'var(--text-secondary)',
            border: '1px solid var(--border)',
            fontSize: '0.8rem',
            cursor: 'pointer',
          }}
        >
          {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          {theme === 'dark' ? 'Light Mode' : 'Dark Mode'}
        </button>
        <p className="text-center text-[10px]" style={{ color: 'var(--text-muted)' }}>
          ⚠️ Not financial advice. Paper trading only.
        </p>
      </div>
    </aside>
  );
}
