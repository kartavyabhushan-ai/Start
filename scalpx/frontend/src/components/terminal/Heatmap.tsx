'use client';

import { useTerminalStore } from '@/store/useTerminalStore';

export default function Heatmap() {
  const marketData = useTerminalStore((state) => state.marketData);
  const items = Object.values(marketData).sort((a, b) => b.opportunity_score - a.opportunity_score).slice(0, 20);

  return (
    <div className="grid grid-cols-5 gap-2">
      {items.map((item) => {
        const score = item.opportunity_score;
        let bg = 'bg-zinc-800';
        if (score > 80) bg = 'bg-green-600/80';
        else if (score > 60) bg = 'bg-green-800/80';
        else if (score < 30) bg = 'bg-red-800/80';
        else if (score < 20) bg = 'bg-red-600/80';

        return (
          <div key={item.symbol} className={`${bg} rounded flex flex-col items-center justify-center p-4 text-xs font-medium`}>
            <span>{item.symbol}</span>
            <span className="font-bold text-lg">{score.toFixed(1)}</span>
          </div>
        );
      })}
      {items.length === 0 && (
        <div className="col-span-5 text-center text-zinc-500 py-8">Waiting for market data...</div>
      )}
    </div>
  );
}
