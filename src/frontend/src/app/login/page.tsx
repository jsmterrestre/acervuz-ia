'use client';

import { useState, useEffect, type FormEvent } from 'react';
import Image from 'next/image';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth';
import { healthCheck } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';

export default function LoginPage() {
  const { login, user, loading: authLoading } = useAuth();
  const router = useRouter();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [serverStatus, setServerStatus] = useState<
    'checking' | 'online' | 'offline'
  >('checking');

  // Redirect if already logged in
  useEffect(() => {
    if (!authLoading && user) {
      router.push('/chat');
    }
  }, [authLoading, user, router]);

  // Check server health
  useEffect(() => {
    let mounted = true;

    const checkHealth = async () => {
      try {
        await healthCheck();
        if (mounted) setServerStatus('online');
      } catch {
        if (mounted) setServerStatus('offline');
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 30000);

    return () => {
      mounted = false;
      clearInterval(interval);
    };
  }, []);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await login(email, password);
    } catch (err) {
      if (err instanceof Error) {
        setError(
          err.message.includes('401')
            ? 'E-mail ou senha incorretos.'
            : 'Erro ao conectar ao servidor. Tente novamente.'
        );
      } else {
        setError('Erro inesperado. Tente novamente.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-parchment px-4">
      <div className="w-full max-w-md">
        <div className="card p-8">
          {/* Logo */}
          <div className="mb-8 text-center">
            <Image
              src="/logo-horizontal.svg"
              alt="acervuz.ia"
              width={280}
              height={75}
              priority
              className="mx-auto h-auto w-[240px]"
            />
            <p className="mt-3 text-sm text-ink-tertiary">
              Inteligência que lê o seu acervo.
            </p>
          </div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-5">
            <Input
              label="E-mail"
              type="email"
              placeholder="seu@email.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              autoComplete="email"
            />

            <Input
              label="Senha"
              type="password"
              placeholder="Sua senha"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              autoComplete="current-password"
            />

            {error && (
              <div className="rounded-md bg-red-50 px-4 py-3 text-sm text-error">
                {error}
              </div>
            )}

            <Button
              type="submit"
              variant="primary"
              size="lg"
              className="w-full"
              disabled={loading || !email || !password}
            >
              {loading ? 'Entrando...' : 'Entrar'}
            </Button>
          </form>
        </div>

        {/* Server status */}
        <div className="mt-6 flex items-center justify-center gap-2 text-xs text-ink-tertiary">
          <span
            className={`inline-block h-2 w-2 rounded-full ${
              serverStatus === 'online'
                ? 'bg-success'
                : serverStatus === 'offline'
                  ? 'bg-error'
                  : 'bg-ink-tertiary animate-pulse'
            }`}
          />
          <span>
            {serverStatus === 'online'
              ? 'Conectado ao servidor'
              : serverStatus === 'offline'
                ? 'Servidor indisponível'
                : 'Verificando conexão...'}
          </span>
        </div>
      </div>
    </div>
  );
}
