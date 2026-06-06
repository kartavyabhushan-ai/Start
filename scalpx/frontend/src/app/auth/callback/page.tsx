'use client';

import { useEffect, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Loader2 } from 'lucide-react';
import { useAuthStore } from '@/store/useAuthStore';

export default function CallbackPage() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const { checkBrokerStatus } = useAuthStore();
  const [status, setStatus] = useState('Exchanging code...');

  useEffect(() => {
    const code = searchParams.get('code');
    if (!code) {
      setStatus('No code found in URL.');
      return;
    }

    const exchangeCode = async () => {
      try {
        const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
        const res = await fetch(`${apiUrl}/api/v1/auth/broker/callback/upstox`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ code })
        });

        if (res.ok) {
          setStatus('Authentication successful! Redirecting...');
          await checkBrokerStatus();
          setTimeout(() => router.push('/'), 1500);
        } else {
          setStatus('Failed to authenticate with broker.');
        }
      } catch (e) {
        setStatus('Error connecting to backend.');
      }
    };

    exchangeCode();
  }, [searchParams, router, checkBrokerStatus]);

  return (
    <div className="flex h-screen items-center justify-center bg-zinc-950 text-white">
      <Card className="w-[400px]">
        <CardHeader>
          <CardTitle>Upstox Authentication</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col items-center justify-center space-y-4">
          <Loader2 className="h-8 w-8 animate-spin" />
          <p>{status}</p>
        </CardContent>
      </Card>
    </div>
  );
}
