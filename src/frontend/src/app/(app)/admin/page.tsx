'use client';

import { useState } from 'react';
import { Tabs, type TabItem } from '@/components/ui/tabs';
import { UsersTab } from '@/components/admin/users-tab';
import { AuditTab } from '@/components/admin/audit-tab';
import { SystemTab } from '@/components/admin/system-tab';

const tabs: TabItem[] = [
  {
    id: 'users',
    label: 'Usuários',
    icon: (
      <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <path d="M11 14v-1.5a3 3 0 00-3-3H5a3 3 0 00-3 3V14" />
        <circle cx="6.5" cy="5" r="2.5" />
        <path d="M14 14v-1.5a3 3 0 00-2-2.83" />
        <path d="M10.5 2.17a3 3 0 010 5.66" />
      </svg>
    ),
  },
  {
    id: 'audit',
    label: 'Auditoria',
    icon: (
      <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <path d="M10 1.5H4.5A1.5 1.5 0 003 3v10a1.5 1.5 0 001.5 1.5h7A1.5 1.5 0 0013 13V4.5L10 1.5z" />
        <polyline points="10,1.5 10,4.5 13,4.5" />
        <line x1="11" y1="8" x2="5" y2="8" />
        <line x1="11" y1="10.5" x2="5" y2="10.5" />
      </svg>
    ),
  },
  {
    id: 'system',
    label: 'Sistema',
    icon: (
      <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="8" cy="8" r="3" />
        <path d="M8 1v1.5M8 13.5V15M1 8h1.5M13.5 8H15M3.05 3.05l1.06 1.06M11.89 11.89l1.06 1.06M3.05 12.95l1.06-1.06M11.89 4.11l1.06-1.06" />
      </svg>
    ),
  },
];

export default function AdminPage() {
  const [activeTab, setActiveTab] = useState('users');

  return (
    <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
      {/* Page header */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-ink-primary">Administração</h1>
        <p className="mt-1 text-sm text-ink-tertiary">
          Gerencie usuários, monitore atividades e acompanhe o status do sistema.
        </p>
      </div>

      {/* Tabs */}
      <Tabs tabs={tabs} activeTab={activeTab} onTabChange={setActiveTab}>
        {activeTab === 'users' && <UsersTab />}
        {activeTab === 'audit' && <AuditTab />}
        {activeTab === 'system' && <SystemTab />}
      </Tabs>
    </div>
  );
}
