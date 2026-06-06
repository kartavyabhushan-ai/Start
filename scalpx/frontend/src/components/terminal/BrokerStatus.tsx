'use client';

import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { useAuthStore } from '@/store/useAuthStore';
import { Power, PowerOff, Loader2 } from 'lucide-react';

export default function BrokerStatus() {
  const { brokerStatus, checkBrokerStatus } = useAuthStore();
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    checkBrokerStatus();
  }, [checkBrokerStatus]);

  const handleLogin = async () => {
    setLoading(true);
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
      const res = await fetch(`${apiUrl}/api/v1/auth/broker/login-url/upstox`);
      const data = await res.json();
      if (data.url) {
        window.location.href = data.url;
      }
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  return (
    <Card className="w-[350px]">
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span>Broker Connection</span>
          <Badge variant={brokerStatus === 'CONNECTED' ? 'default' : 'destructive'}>
            {brokerStatus}
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent>
        {brokerStatus === 'CONNECTED' ? (
          <div className="flex items-center text-green-500 space-x-2">
            <Power size={20} />
            <span>Upstox API Active</span>
          </div>
        ) : (
          <div className="flex flex-col space-y-4">
            <div className="flex items-center text-red-500 space-x-2">
              <PowerOff size={20} />
              <span>Not connected to Upstox</span>
            </div>
            <Button onClick={handleLogin} disabled={loading} className="w-full">
              {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
              Login to Upstox
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
