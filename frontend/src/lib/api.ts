import type { Comparison, ESI, Patient, WardState } from '../types';

const API_BASE = (import.meta.env.VITE_API_BASE || 'http://localhost:8000').replace(/\/$/, '');

async function request<T>(endpoint: string, init: { method?: string; body?: unknown } = {}): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE}${endpoint}`, {
      method: init.method ?? 'GET',
      headers: init.body !== undefined ? { 'Content-Type': 'application/json' } : undefined,
      body: init.body !== undefined ? JSON.stringify(init.body) : undefined,
    });
  } catch {
    throw new Error(`Can't reach the EM-Queue API at ${API_BASE}. Start it with: uvicorn src.api:app --reload`);
  }
  if (res.status === 204) return undefined as T;
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    const d = data?.detail;
    throw new Error(typeof d === 'string' ? d : Array.isArray(d) ? d[0]?.msg ?? 'Invalid request' : `Request failed (${res.status})`);
  }
  return data as T;
}

export const api = {
  state: () => request<WardState>('/api/state'),
  admit: (body: { name?: string; esi: ESI; est_mins?: number }) => request<Patient>('/api/patients', { method: 'POST', body }),
  discharge: (id: number) => request<Patient>(`/api/patients/${id}/discharge`, { method: 'POST' }),
  tick: (minutes = 1) => request<{ ok: boolean; time: number }>('/api/tick', { method: 'POST', body: { minutes } }),
  assignNext: () => request<{ assigned: boolean }>('/api/assign_next', { method: 'POST' }),
  seed: (n = 5) => request<{ seeded: number }>(`/api/seed?n=${n}`, { method: 'POST' }),
  reset: (body?: { doctors: number; beds: number; policy: 'priority' | 'fifo'; seed_patients: number }) =>
    request<{ status: string }>('/api/reset', { method: 'POST', body: body ?? {} }),
  addDoctor: (name?: string) => request<{ id: number }>('/api/doctors', { method: 'POST', body: { name } }),
  removeDoctor: (id: number) => request<void>(`/api/doctors/${id}`, { method: 'DELETE' }),
  addBed: () => request<{ id: number }>('/api/beds', { method: 'POST' }),
  removeBed: (id: number) => request<void>(`/api/beds/${id}`, { method: 'DELETE' }),
  compare: (body: { duration_minutes: number; arrivals_per_hour: number; doctors: number; beds: number; seed: number }) =>
    request<Comparison>('/api/compare', { method: 'POST', body }),
};

export default api;
