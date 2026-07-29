'use client';

import { useCallback, useEffect, useState } from 'react';
import { fetchApi } from '@/lib/api';
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell, TableSkeleton } from '@/components/ui/table';
import { Pagination } from '@/components/ui/pagination';
import { Modal } from '@/components/ui/modal';
import { EmptyState } from '@/components/ui/empty-state';

/* ---------- Types ---------- */

interface User {
  id: string;
  name: string;
  email: string;
  role: string;
  is_active?: boolean;
}

interface UsersResponse {
  users: User[];
  total: number;
}

/* ---------- Role helpers ---------- */

const roleBadgeStyles: Record<string, string> = {
  admin: 'bg-ochre/15 text-ochre border-ochre/30',
  advogado: 'bg-tinta/10 text-tinta border-tinta/20',
  paralegal: 'bg-slate-100 text-slate-600 border-slate-200',
};

const roleLabels: Record<string, string> = {
  admin: 'Admin',
  advogado: 'Advogado',
  paralegal: 'Paralegal',
};

function RoleBadge({ role }: { role: string }) {
  const styles = roleBadgeStyles[role] || 'bg-parchment-muted text-ink-tertiary border-border';
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${styles}`}>
      {roleLabels[role] || role}
    </span>
  );
}

/* ---------- New user form ---------- */

interface NewUserFormData {
  name: string;
  email: string;
  password: string;
  role: string;
}

function NewUserForm({ onSubmit, onCancel, loading }: { onSubmit: (data: NewUserFormData) => void; onCancel: () => void; loading: boolean }) {
  const [form, setForm] = useState<NewUserFormData>({ name: '', email: '', password: '', role: 'advogado' });

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    onSubmit(form);
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4">
      <div>
        <label className="mb-1 block text-sm font-medium text-ink-secondary">Nome</label>
        <input
          type="text"
          required
          value={form.name}
          onChange={(e) => setForm({ ...form, name: e.target.value })}
          className="h-10 w-full rounded-lg border border-border px-3 text-sm focus:border-tinta focus:outline-none focus:ring-2 focus:ring-tinta/10"
        />
      </div>
      <div>
        <label className="mb-1 block text-sm font-medium text-ink-secondary">E-mail</label>
        <input
          type="email"
          required
          value={form.email}
          onChange={(e) => setForm({ ...form, email: e.target.value })}
          className="h-10 w-full rounded-lg border border-border px-3 text-sm focus:border-tinta focus:outline-none focus:ring-2 focus:ring-tinta/10"
        />
      </div>
      <div>
        <label className="mb-1 block text-sm font-medium text-ink-secondary">Senha</label>
        <input
          type="password"
          required
          minLength={6}
          value={form.password}
          onChange={(e) => setForm({ ...form, password: e.target.value })}
          className="h-10 w-full rounded-lg border border-border px-3 text-sm focus:border-tinta focus:outline-none focus:ring-2 focus:ring-tinta/10"
        />
      </div>
      <div>
        <label className="mb-1 block text-sm font-medium text-ink-secondary">Cargo</label>
        <select
          value={form.role}
          onChange={(e) => setForm({ ...form, role: e.target.value })}
          className="h-10 w-full rounded-lg border border-border bg-white px-3 text-sm focus:border-tinta focus:outline-none focus:ring-2 focus:ring-tinta/10"
        >
          <option value="advogado">Advogado</option>
          <option value="paralegal">Paralegal</option>
          <option value="admin">Admin</option>
        </select>
      </div>
      <div className="flex justify-end gap-3 pt-2">
        <button type="button" onClick={onCancel} className="rounded-lg border border-border px-4 py-2 text-sm font-medium text-ink-secondary hover:bg-parchment-muted">
          Cancelar
        </button>
        <button
          type="submit"
          disabled={loading}
          className="rounded-lg bg-tinta px-4 py-2 text-sm font-medium text-white hover:bg-tinta-light disabled:opacity-50"
        >
          {loading ? 'Criando...' : 'Criar usuário'}
        </button>
      </div>
    </form>
  );
}

/* ---------- Main component ---------- */

export function UsersTab() {
  const [users, setUsers] = useState<User[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [perPage, setPerPage] = useState(20);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [creating, setCreating] = useState(false);
  const [editingRole, setEditingRole] = useState<string | null>(null);

  const fetchUsers = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchApi<UsersResponse>(`/api/admin/users?page=${page}&per_page=${perPage}`);
      setUsers(data.users);
      setTotal(data.total);
    } catch (err) {
      console.error('Failed to fetch users', err);
    } finally {
      setLoading(false);
    }
  }, [page, perPage]);

  useEffect(() => {
    fetchUsers();
  }, [fetchUsers]);

  async function handleCreateUser(data: NewUserFormData) {
    setCreating(true);
    try {
      await fetchApi('/api/auth/register', {
        method: 'POST',
        body: JSON.stringify(data),
      });
      setModalOpen(false);
      fetchUsers();
    } catch (err) {
      console.error('Failed to create user', err);
    } finally {
      setCreating(false);
    }
  }

  async function handleRoleChange(userId: string, newRole: string) {
    try {
      await fetchApi(`/api/admin/users/${userId}/role`, {
        method: 'PATCH',
        body: JSON.stringify({ role: newRole }),
      });
      setUsers((prev) => prev.map((u) => (u.id === userId ? { ...u, role: newRole } : u)));
      setEditingRole(null);
    } catch (err) {
      console.error('Failed to update role', err);
    }
  }

  if (loading) return <TableSkeleton columns={5} rows={6} />;

  if (!loading && users.length === 0) {
    return (
      <EmptyState
        icon={
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
            <path d="M16 21v-2a4 4 0 00-4-4H6a4 4 0 00-4-4v2" /><circle cx="9" cy="7" r="4" /><path d="M22 21v-2a4 4 0 00-3-3.87" /><path d="M16 3.13a4 4 0 010 7.75" />
          </svg>
        }
        title="Nenhum usuário encontrado"
        description="Adicione o primeiro usuário ao sistema."
        action={
          <button onClick={() => setModalOpen(true)} className="rounded-lg bg-tinta px-4 py-2 text-sm font-medium text-white hover:bg-tinta-light">
            Novo usuário
          </button>
        }
      />
    );
  }

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <p className="text-sm text-ink-tertiary">{total} usuário{total !== 1 ? 's' : ''} cadastrado{total !== 1 ? 's' : ''}</p>
        <button
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-2 rounded-lg bg-tinta px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-tinta-light"
        >
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
            <path d="M8 3v10M3 8h10" />
          </svg>
          Novo usuário
        </button>
      </div>

      {/* Table */}
      <Table striped>
        <TableHeader>
          <TableRow>
            <TableHead>Nome</TableHead>
            <TableHead>E-mail</TableHead>
            <TableHead>Cargo</TableHead>
            <TableHead>Status</TableHead>
            <TableHead>Ações</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {users.map((user) => (
            <TableRow key={user.id}>
              <TableCell className="font-medium text-ink-primary">{user.name}</TableCell>
              <TableCell>{user.email}</TableCell>
              <TableCell>
                {editingRole === user.id ? (
                  <select
                    autoFocus
                    defaultValue={user.role}
                    onChange={(e) => handleRoleChange(user.id, e.target.value)}
                    onBlur={() => setEditingRole(null)}
                    className="h-8 rounded-md border border-border bg-white px-2 text-xs focus:outline-none focus:ring-2 focus:ring-tinta/10"
                  >
                    <option value="admin">Admin</option>
                    <option value="advogado">Advogado</option>
                    <option value="paralegal">Paralegal</option>
                  </select>
                ) : (
                  <RoleBadge role={user.role} />
                )}
              </TableCell>
              <TableCell>
                <span className={`inline-flex items-center gap-1.5 text-xs font-medium ${user.is_active !== false ? 'text-success' : 'text-ink-tertiary'}`}>
                  <span className={`h-1.5 w-1.5 rounded-full ${user.is_active !== false ? 'bg-success' : 'bg-ink-tertiary'}`} />
                  {user.is_active !== false ? 'Ativo' : 'Inativo'}
                </span>
              </TableCell>
              <TableCell>
                <button
                  onClick={() => setEditingRole(user.id)}
                  className="text-xs font-medium text-tinta hover:text-tinta-light"
                >
                  Editar cargo
                </button>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>

      {/* Pagination */}
      <Pagination
        currentPage={page}
        totalItems={total}
        perPage={perPage}
        onPageChange={setPage}
        onPerPageChange={(pp) => {
          setPerPage(pp);
          setPage(1);
        }}
      />

      {/* New user modal */}
      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Novo usuário" size="sm">
        <NewUserForm onSubmit={handleCreateUser} onCancel={() => setModalOpen(false)} loading={creating} />
      </Modal>
    </div>
  );
}
