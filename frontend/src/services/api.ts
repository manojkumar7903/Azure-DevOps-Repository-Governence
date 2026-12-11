import type { Assessment, Finding, Overview, Repository, Settings } from '../types/api';

const baseUrl = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');
const requestTimeoutMs = 15000;

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), requestTimeoutMs);
  try {
    const response = await fetch(`${baseUrl}/api/v1${path}`, { credentials: 'same-origin', ...init, signal: controller.signal });
    const body = await response.text();
    let payload: unknown;
    try { payload = body ? JSON.parse(body) : undefined; } catch { throw new Error(`Invalid JSON response (${response.status})`); }
    if (!response.ok) {
      if (response.status === 401) window.dispatchEvent(new Event('ado:auth-expired'));
      const detail = typeof payload === 'object' && payload !== null && 'detail' in payload
        ? String((payload as { detail: unknown }).detail)
        : `API request failed (${response.status})`;
      throw new Error(detail);
    }
    return payload as T;
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') throw new Error(`API request timed out after ${requestTimeoutMs / 1000}s`);
    throw error;
  } finally {
    window.clearTimeout(timeout);
  }
}

async function get<T>(path: string): Promise<T> {
  return request<T>(path);
}

export const api = {
  authSession: async () => {
    const response = await fetch(`${baseUrl}/auth/session`, { credentials: 'same-origin' });
    if (!response.ok) throw new Error('Unable to verify your sign-in session');
    return response.json() as Promise<{ authenticated: boolean; sign_in_available: boolean; demo_mode?: boolean; display_name?: string; username?: string; organization?: string }>;
  },
  logout: async () => {
    const response = await fetch(`${baseUrl}/auth/logout`, { method: 'POST', credentials: 'same-origin' });
    if (!response.ok) throw new Error('Unable to sign out');
  },
  clearSession: async () => {
    const response = await fetch(`${baseUrl}/api/v1/session/clear`, { method: 'POST', credentials: 'same-origin' });
    if (!response.ok) throw new Error('Unable to clear session data');
  },
  overview: () => get<Overview>('/overview'),
  repositories: () => get<Repository[]>('/repositories'),
  repository: (id: string) => get<Repository>(`/repositories/${encodeURIComponent(id)}`),
  assessment: (id: string) => get<Assessment>(`/repositories/${encodeURIComponent(id)}/assessment`),
  findings: (severity?: string) => get<Finding[]>(`/findings${severity ? `?severity=${encodeURIComponent(severity)}` : ''}`),
  history: (repositoryId?: string) => get<Assessment[]>(`/history${repositoryId ? `?repository_id=${encodeURIComponent(repositoryId)}` : ''}`),
  assessments: () => get<Assessment[]>('/assessments'),
  runAssessment: () => request<Assessment[]>('/assessments/run', { method: 'POST' }),
  settings: () => get<Settings>('/settings'),
};
