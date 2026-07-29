const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? '';

export function getApiBaseUrl(): string {
  return API_BASE_URL;
}

interface FetchOptions extends RequestInit {
  skipAuth?: boolean;
}

export class ApiError extends Error {
  constructor(
    public status: number,
    public statusText: string,
    public body?: unknown
  ) {
    super(`API Error ${status}: ${statusText}`);
    this.name = 'ApiError';
  }
}

function getToken(): string | null {
  if (typeof window === 'undefined') return null;
  return localStorage.getItem('acervuz_token');
}

export async function fetchApi<T = unknown>(
  endpoint: string,
  options: FetchOptions = {}
): Promise<T> {
  const { skipAuth = false, headers: customHeaders, ...restOptions } = options;

  const headers: Record<string, string> = {
    ...(customHeaders as Record<string, string>),
  };

  if (!skipAuth) {
    const token = getToken();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
  }

  if (
    !(restOptions.body instanceof FormData) &&
    !headers['Content-Type']
  ) {
    headers['Content-Type'] = 'application/json';
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...restOptions,
    headers,
  });

  if (!response.ok) {
    let body: unknown;
    try {
      body = await response.json();
    } catch {
      body = await response.text().catch(() => null);
    }
    throw new ApiError(response.status, response.statusText, body);
  }

  const contentType = response.headers.get('content-type');
  if (contentType?.includes('application/json')) {
    return response.json() as Promise<T>;
  }

  return response.text() as unknown as T;
}

// ---------- Auth ----------

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export async function login(
  email: string,
  password: string
): Promise<LoginResponse> {
  const formData = new URLSearchParams();
  formData.append('username', email);
  formData.append('password', password);

  return fetchApi<LoginResponse>('/api/auth/login', {
    method: 'POST',
    body: formData.toString(),
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    skipAuth: true,
  });
}

export interface RegisterData {
  name: string;
  email: string;
  password: string;
  role?: string;
}

export async function register(data: RegisterData) {
  return fetchApi('/api/auth/register', {
    method: 'POST',
    body: JSON.stringify(data),
    skipAuth: true,
  });
}

// ---------- Chat ----------

export interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ConversationsResponse {
  conversations: Conversation[];
}

export async function getConversations(): Promise<ConversationsResponse> {
  return fetchApi<ConversationsResponse>('/api/chat/conversations');
}

export interface SendMessageData {
  conversation_id?: string;
  message: string;
  mode?: string;
}

export interface Source {
  document_id: string;
  title: string;
  chunk: string;
  relevance: number;
}

export interface MessageResponse {
  conversation_id: string;
  message_id: string;
  response: string;
  sources: Source[];
  mode: string;
  has_sufficient_context: boolean;
}

export async function sendMessage(
  data: SendMessageData
): Promise<MessageResponse> {
  return fetchApi<MessageResponse>('/api/chat/message', {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

// ---------- Documents ----------

export interface DocumentMetadata {
  category?: string;
  tags?: string[];
}

export async function uploadDocument(
  file: File,
  metadata?: DocumentMetadata
) {
  const formData = new FormData();
  formData.append('file', file);

  const params = new URLSearchParams();
  if (metadata?.category) params.set('category', metadata.category);
  if (metadata?.tags) params.set('tags', metadata.tags.join(','));

  const queryString = params.toString();
  const endpoint = `/api/documents/upload${queryString ? `?${queryString}` : ''}`;

  return fetchApi(endpoint, {
    method: 'POST',
    body: formData,
  });
}

export interface DocumentsParams {
  page?: number;
  per_page?: number;
  search?: string;
}

export interface Document {
  id: string;
  title: string;
  filename: string;
  category: string;
  status: string;
  uploaded_at: string;
  size: number;
}

export interface DocumentsResponse {
  documents: Document[];
  total: number;
  page: number;
  per_page: number;
}

export async function getDocuments(
  params?: DocumentsParams
): Promise<DocumentsResponse> {
  const searchParams = new URLSearchParams();
  if (params?.page) searchParams.set('page', String(params.page));
  if (params?.per_page) searchParams.set('per_page', String(params.per_page));
  if (params?.search) searchParams.set('search', params.search);

  const queryString = searchParams.toString();
  return fetchApi<DocumentsResponse>(
    `/api/documents${queryString ? `?${queryString}` : ''}`
  );
}

// ---------- Admin ----------

export async function getAdminUsers() {
  return fetchApi('/api/admin/users');
}

export async function getAuditLogs() {
  return fetchApi('/api/admin/audit');
}

export async function getSystemStatus() {
  return fetchApi('/api/admin/status');
}

// ---------- Health ----------

export async function healthCheck() {
  return fetchApi('/api/health', { skipAuth: true });
}
