'use client';

import { useEffect, useState } from 'react';
import Image from 'next/image';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import {
  MessageSquare,
  FileText,
  Settings,
  Search,
  LogOut,
  ChevronDown,
  User,
  Menu,
  X,
} from 'lucide-react';
import { useAuth } from '@/lib/auth';
import { healthCheck } from '@/lib/api';

interface NavItem {
  label: string;
  href: string;
  icon: React.ReactNode;
  adminOnly?: boolean;
}

const NAV_ITEMS: NavItem[] = [
  {
    label: 'Chat',
    href: '/chat',
    icon: <MessageSquare size={20} />,
  },
  {
    label: 'Documentos',
    href: '/documents',
    icon: <FileText size={20} />,
  },
  {
    label: 'Admin',
    href: '/admin',
    icon: <Settings size={20} />,
    adminOnly: true,
  },
];

export default function AppLayout({ children }: { children: React.ReactNode }) {
  const { user, loading, logout } = useAuth();
  const router = useRouter();
  const pathname = usePathname();

  const [serverOnline, setServerOnline] = useState(true);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  // Redirect unauthenticated users
  useEffect(() => {
    if (!loading && !user) {
      router.push('/login');
    }
  }, [loading, user, router]);

  // Health check polling
  useEffect(() => {
    let mounted = true;

    const check = async () => {
      try {
        await healthCheck();
        if (mounted) setServerOnline(true);
      } catch {
        if (mounted) setServerOnline(false);
      }
    };

    check();
    const interval = setInterval(check, 30000);
    return () => {
      mounted = false;
      clearInterval(interval);
    };
  }, []);

  // Close dropdown on outside click
  useEffect(() => {
    const handleClick = () => setDropdownOpen(false);
    if (dropdownOpen) {
      document.addEventListener('click', handleClick);
      return () => document.removeEventListener('click', handleClick);
    }
  }, [dropdownOpen]);

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-tinta border-t-transparent" />
      </div>
    );
  }

  const filteredNav = NAV_ITEMS.filter(
    (item) => !item.adminOnly || user.role === 'admin'
  );

  const userInitials = user.name
    ? user.name
        .split(' ')
        .map((n) => n[0])
        .join('')
        .toUpperCase()
        .slice(0, 2)
    : user.email[0].toUpperCase();

  return (
    <div className="flex h-screen overflow-hidden bg-surface">
      {/* Mobile sidebar overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-black/50 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-border bg-white transition-transform lg:static lg:translate-x-0 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        {/* Sidebar header */}
        <div className="flex h-16 items-center justify-between border-b border-border px-5">
          <Link href="/chat" className="flex items-center gap-2">
            <Image
              src="/logo-monogram.svg"
              alt="acervuz.ia"
              width={28}
              height={28}
              priority
              className="h-7 w-7"
            />
            <span className="font-display text-lg font-semibold tracking-display text-tinta">
              acervuz<span className="text-ochre">.ia</span>
            </span>
          </Link>
          <button
            onClick={() => setSidebarOpen(false)}
            className="rounded-md p-1 text-ink-tertiary hover:bg-parchment-muted lg:hidden"
          >
            <X size={20} />
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 space-y-1 px-3 py-4">
          {filteredNav.map((item) => {
            const isActive = pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setSidebarOpen(false)}
                className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-tinta text-white'
                    : 'text-ink-secondary hover:bg-parchment-muted hover:text-ink-primary'
                }`}
              >
                {item.icon}
                {item.label}
              </Link>
            );
          })}
        </nav>

        {/* Sidebar footer */}
        <div className="border-t border-border p-4">
          <div className="text-xs text-ink-tertiary">
            {user.role === 'admin' ? 'Administrador' : 'Usuário'}
          </div>
          <div className="mt-0.5 truncate text-sm font-medium text-ink-primary">
            {user.name}
          </div>
        </div>
      </aside>

      {/* Main area */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Top navbar */}
        <header className="flex h-16 shrink-0 items-center gap-4 border-b border-border bg-white px-4 lg:px-6">
          {/* Mobile menu button */}
          <button
            onClick={() => setSidebarOpen(true)}
            className="rounded-md p-1.5 text-ink-tertiary hover:bg-parchment-muted lg:hidden"
          >
            <Menu size={20} />
          </button>

          {/* Global search */}
          <div className="relative flex-1 max-w-lg mx-auto">
            <Search
              size={16}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-tertiary"
            />
            <input
              type="text"
              placeholder="Buscar documentos, conversas..."
              className="w-full rounded-lg border border-border bg-parchment py-2 pl-9 pr-4 text-sm text-ink-primary placeholder:text-ink-tertiary focus:border-tinta focus:outline-none focus:ring-1 focus:ring-tinta"
            />
          </div>

          {/* Right section */}
          <div className="flex items-center gap-3">
            {/* Status indicator */}
            <span
              title={serverOnline ? 'Servidor online' : 'Servidor offline'}
              className={`h-2 w-2 rounded-full ${
                serverOnline ? 'bg-success' : 'bg-error'
              }`}
            />

            {/* User dropdown */}
            <div className="relative">
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  setDropdownOpen((prev) => !prev);
                }}
                className="flex items-center gap-2 rounded-lg px-2 py-1.5 text-sm hover:bg-parchment-muted"
              >
                <div className="flex h-8 w-8 items-center justify-center rounded-full bg-tinta text-xs font-semibold text-white">
                  {userInitials}
                </div>
                <ChevronDown size={14} className="text-ink-tertiary" />
              </button>

              {dropdownOpen && (
                <div className="absolute right-0 top-full z-50 mt-1 w-56 rounded-lg border border-border bg-white py-1 shadow-lg">
                  <div className="border-b border-border px-4 py-3">
                    <p className="text-sm font-medium text-ink-primary">
                      {user.name}
                    </p>
                    <p className="text-xs text-ink-tertiary">{user.email}</p>
                  </div>
                  <Link
                    href="/profile"
                    className="flex items-center gap-2 px-4 py-2 text-sm text-ink-secondary hover:bg-parchment-muted"
                    onClick={() => setDropdownOpen(false)}
                  >
                    <User size={16} />
                    Meu perfil
                  </Link>
                  <button
                    onClick={logout}
                    className="flex w-full items-center gap-2 px-4 py-2 text-sm text-error hover:bg-parchment-muted"
                  >
                    <LogOut size={16} />
                    Sair
                  </button>
                </div>
              )}
            </div>
          </div>
        </header>

        {/* Main content */}
        <main className="flex-1 overflow-auto bg-parchment">
          {children}
        </main>
      </div>
    </div>
  );
}
