'use client';

import {
  createContext,
  useContext,
  useEffect,
  useState,
  useCallback,
  type ReactNode,
} from 'react';
import { useRouter } from 'next/navigation';
import { login as apiLogin, healthCheck } from '@/lib/api';

export interface User {
  id: string;
  name: string;
  email: string;
  role: string;
}

interface AuthContextValue {
  user: User | null;
  token: string | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

const TOKEN_KEY = 'acervuz_token';
const USER_KEY = 'acervuz_user';

function decodeJwtPayload(token: string): Record<string, unknown> | null {
  try {
    const base64Url = token.split('.')[1];
    if (!base64Url) return null;
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join('')
    );
    return JSON.parse(jsonPayload);
  } catch {
    return null;
  }
}

function extractUserFromToken(token: string): User | null {
  const payload = decodeJwtPayload(token);
  if (!payload) return null;

  return {
    id: (payload.sub as string) ?? (payload.id as string) ?? '',
    name: (payload.name as string) ?? (payload.email as string) ?? '',
    email: (payload.email as string) ?? (payload.sub as string) ?? '',
    role: (payload.role as string) ?? 'user',
  };
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    const savedToken = localStorage.getItem(TOKEN_KEY);
    const savedUser = localStorage.getItem(USER_KEY);

    if (!savedToken) {
      setLoading(false);
      return;
    }

    // Restore user from localStorage cache
    if (savedUser) {
      try {
        setUser(JSON.parse(savedUser));
      } catch {
        // ignore parse errors
      }
    }

    setToken(savedToken);

    // Validate token by calling health or decoding JWT
    const payload = decodeJwtPayload(savedToken);
    if (payload) {
      const exp = payload.exp as number | undefined;
      if (exp && exp * 1000 < Date.now()) {
        // Token expired
        localStorage.removeItem(TOKEN_KEY);
        localStorage.removeItem(USER_KEY);
        setToken(null);
        setUser(null);
        setLoading(false);
        return;
      }

      const extractedUser = extractUserFromToken(savedToken);
      if (extractedUser) {
        setUser(extractedUser);
        localStorage.setItem(USER_KEY, JSON.stringify(extractedUser));
      }
    }

    // Verify backend is reachable
    healthCheck()
      .catch(() => {
        // Backend down — keep local state but don't force logout
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  const login = useCallback(
    async (email: string, password: string) => {
      const response = await apiLogin(email, password);
      const newToken = response.access_token;

      localStorage.setItem(TOKEN_KEY, newToken);
      // Also set cookie for middleware SSR check
      document.cookie = `acervuz_token=${newToken}; path=/; max-age=${60 * 60 * 24}; SameSite=Lax`;
      setToken(newToken);

      const extractedUser = extractUserFromToken(newToken);
      const userObj = extractedUser ?? {
        id: '',
        name: email.split('@')[0],
        email,
        role: 'user',
      };

      localStorage.setItem(USER_KEY, JSON.stringify(userObj));
      setUser(userObj);

      // Use window.location for reliable redirect after login
      const params = new URLSearchParams(window.location.search);
      const redirect = params.get('redirect') || '/chat';
      window.location.href = redirect;
    },
    [router]
  );

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    document.cookie = 'acervuz_token=; path=/; max-age=0';
    setToken(null);
    setUser(null);
    router.push('/login');
  }, [router]);

  return (
    <AuthContext.Provider value={{ user, token, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
