'use client';

import BrokerStatus from '@/components/terminal/BrokerStatus';
import ScannerTable from '@/components/terminal/ScannerTable';
import Heatmap from '@/components/terminal/Heatmap';
import { useWebSocket } from '@/lib/useWebSocket';

export default function Home() {
  // Initialize WebSocket connection
  useWebSocket();

  return (
    <div className="flex min-h-screen flex-col bg-zinc-950 p-6 text-white space-y-6">
      <header className="flex items-center justify-between border-b border-zinc-800 pb-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">ScalpX</h1>
          <p className="text-sm text-zinc-400">Advanced Intraday Scalping Intelligence Terminal</p>
        </div>
        <BrokerStatus />
      </header>

      <main className="flex-1 grid grid-cols-12 gap-6">
        {/* Left Panel: Scanner */}
        <div className="col-span-8 space-y-4">
          <h2 className="text-xl font-semibold">Opportunity Scanner</h2>
          <ScannerTable />
        </div>

        {/* Right Panel: Heatmap */}
        <div className="col-span-4 space-y-4">
          <h2 className="text-xl font-semibold">Live Heatmap</h2>
          <Heatmap />
        </div>
      </main>
    </div>
  );
}
