import { create } from 'zustand';

interface AuthState {
  brokerStatus: 'CONNECTED' | 'EXPIRED' | 'DISCONNECTED' | 'RECONNECTING';
  setBrokerStatus: (status: 'CONNECTED' | 'EXPIRED' | 'DISCONNECTED' | 'RECONNECTING') => void;
  checkBrokerStatus: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  brokerStatus: 'DISCONNECTED',
  setBrokerStatus: (status) => set({ brokerStatus: status }),
  checkBrokerStatus: async () => {
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
      const res = await fetch(`${apiUrl}/api/v1/auth/broker/status/upstox`);
      const data = await res.json();
      set({ brokerStatus: data.status as any });
    } catch (e) {
      set({ brokerStatus: 'DISCONNECTED' });
    }
  },
}));
