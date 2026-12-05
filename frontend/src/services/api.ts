import type { Assessment, Finding, Overview, Repository, Settings } from '../types/api';

const baseUrl = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001').replace(/\/$/, '');

async function get<T>(path: string): Promise<T> {
  const response = await fetch(`${baseUrl}/api/v1${path}`);
  if (!response.ok) throw new Error(`API request failed (${response.status})`);
  return response.json() as Promise<T>;
}

export const api = {
  overview: () => get<Overview>('/overview'),
  repositories: () => get<Repository[]>('/repositories'),
  repository: (id: string) => get<Repository>(`/repositories/${encodeURIComponent(id)}`),
  assessment: (id: string) => get<Assessment>(`/repositories/${encodeURIComponent(id)}/assessment`),
  findings: (severity?: string) => get<Finding[]>(`/findings${severity ? `?severity=${encodeURIComponent(severity)}` : ''}`),
  history: (repositoryId?: string) => get<Assessment[]>(`/history${repositoryId ? `?repository_id=${encodeURIComponent(repositoryId)}` : ''}`),
  assessments: () => get<Assessment[]>('/assessments'),
  runAssessment: async () => {
    const response = await fetch(`${baseUrl}/api/v1/assessments/run`, { method: 'POST' });
    if (!response.ok) throw new Error(`Assessment refresh failed (${response.status})`);
    return response.json() as Promise<Assessment[]>;
  },
  settings: () => get<Settings>('/settings'),
};
