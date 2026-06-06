import { create } from 'zustand';

export interface TickData {
  symbol: string;
  instrument_key: string;
  ltp: number;
  vwap: number;
  rvol: number;
  opportunity_score: number;
  timestamp: number;
}

interface TerminalState {
  marketData: Record<string, TickData>;
  updateMarketData: (data: TickData) => void;
}

export const useTerminalStore = create<TerminalState>((set) => ({
  marketData: {},
  updateMarketData: (data) =>
    set((state) => ({
      marketData: {
        ...state.marketData,
        [data.symbol]: data,
      },
    })),
}));
