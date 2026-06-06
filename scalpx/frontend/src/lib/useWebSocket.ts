'use client';

import { useEffect, useRef } from 'react';
import { useTerminalStore } from '@/store/useTerminalStore';

export function useWebSocket() {
  const ws = useRef<WebSocket | null>(null);
  const { updateMarketData } = useTerminalStore();

  useEffect(() => {
    const wsUrl = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8001';
    ws.current = new WebSocket(`${wsUrl}/ws/v1/terminal`);

    ws.current.onopen = () => {
      console.log('WS Connected');
      ws.current?.send(
        JSON.stringify({
          action: 'subscribe',
          topics: ['ticks:all', 'analytics:all'],
        })
      );
    };

    ws.current.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        if (payload.topic === 'analytics') {
          updateMarketData(payload.data);
        }
      } catch (e) {
        console.error('WS parse error', e);
      }
    };

    ws.current.onclose = () => {
      console.log('WS Disconnected');
    };

    return () => {
      ws.current?.close();
    };
  }, [updateMarketData]);

  return ws;
}
