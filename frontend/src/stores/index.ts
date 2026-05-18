/** Zustand stores for global state management */

import { create } from 'zustand';

// ─── Theme Store ─────────────────────────────────

interface ThemeStore {
  theme: 'dark' | 'light';
  toggleTheme: () => void;
}

export const useThemeStore = create<ThemeStore>((set) => ({
  theme: 'dark',
  toggleTheme: () =>
    set((state) => {
      const newTheme = state.theme === 'dark' ? 'light' : 'dark';
      if (typeof document !== 'undefined') {
        document.documentElement.setAttribute('data-theme', newTheme);
      }
      return { theme: newTheme };
    }),
}));

// ─── Portfolio Store ─────────────────────────────

interface PortfolioState {
  portfolio: any | null;
  loading: boolean;
  setPortfolio: (data: any) => void;
  setLoading: (loading: boolean) => void;
}

export const usePortfolioStore = create<PortfolioState>((set) => ({
  portfolio: null,
  loading: false,
  setPortfolio: (data) => set({ portfolio: data }),
  setLoading: (loading) => set({ loading }),
}));

// ─── Signals Store ───────────────────────────────

interface SignalsState {
  signals: any[];
  scanning: boolean;
  lastScan: string | null;
  setSignals: (signals: any[]) => void;
  setScanning: (scanning: boolean) => void;
  setLastScan: (time: string) => void;
}

export const useSignalsStore = create<SignalsState>((set) => ({
  signals: [],
  scanning: false,
  lastScan: null,
  setSignals: (signals) => set({ signals }),
  setScanning: (scanning) => set({ scanning }),
  setLastScan: (time) => set({ lastScan: time }),
}));

// ─── Market Store ────────────────────────────────

interface MarketState {
  regime: any | null;
  indices: any | null;
  setRegime: (regime: any) => void;
  setIndices: (indices: any) => void;
}

export const useMarketStore = create<MarketState>((set) => ({
  regime: null,
  indices: null,
  setRegime: (regime) => set({ regime }),
  setIndices: (indices) => set({ indices }),
}));
