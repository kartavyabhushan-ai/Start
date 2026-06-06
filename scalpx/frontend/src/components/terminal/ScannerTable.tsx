'use client';

import { useMemo } from 'react';
import { AgGridReact } from 'ag-grid-react';
import 'ag-grid-community/styles/ag-grid.css';
import 'ag-grid-community/styles/ag-theme-alpine.css'; // You can use custom dark theme css
import { useTerminalStore } from '@/store/useTerminalStore';
import { ColDef } from 'ag-grid-community';

export default function ScannerTable() {
  const marketData = useTerminalStore((state) => state.marketData);

  const rowData = useMemo(() => {
    return Object.values(marketData).sort(
      (a, b) => b.opportunity_score - a.opportunity_score
    );
  }, [marketData]);

  const columnDefs: ColDef[] = [
    { field: 'symbol', headerName: 'Symbol', flex: 1 },
    {
      field: 'opportunity_score',
      headerName: 'Score',
      flex: 1,
      cellRenderer: (params: any) => {
        const score = params.value?.toFixed(2) || 0;
        const color = score > 80 ? 'text-green-500' : score > 50 ? 'text-yellow-500' : 'text-zinc-500';
        return `<span class="font-bold ${color}">${score}</span>`;
      }
    },
    { field: 'ltp', headerName: 'LTP', flex: 1, valueFormatter: (p) => p.value?.toFixed(2) },
    { field: 'vwap', headerName: 'VWAP', flex: 1, valueFormatter: (p) => p.value?.toFixed(2) },
    { field: 'rvol', headerName: 'RVOL', flex: 1, valueFormatter: (p) => p.value?.toFixed(2) },
  ];

  return (
    <div className="ag-theme-alpine-dark w-full h-[400px]">
      <AgGridReact
        rowData={rowData}
        columnDefs={columnDefs}
        animateRows={true}
        rowSelection="single"
      />
    </div>
  );
}
