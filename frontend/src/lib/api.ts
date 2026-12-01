import type { Patient, Doctor, Bed, SystemEvent, ResourcesResponse } from '../types';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  const response = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`API Request failed (${response.status}): ${errorText}`);
  }

  return response.json();
}

export const api = {
  // Patient endpoints
  admitPatient: (data: { name: string; severity?: number; triage_ui?: number; est_mins?: number }) =>
    request<{ status: string; patient: Patient }>('/api/patient', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  getPatients: () => request<Patient[]>('/api/patients'),

  deletePatient: (id: number | string) =>
    request<{ status: string; id: number | string }>(`/patients/${id}`, {
      method: 'DELETE',
    }),

  quickAdmitLevel1: (name?: string) =>
    request<{ status: string; patient: Patient }>('/patients/quick', {
      method: 'POST',
      body: JSON.stringify({ name }),
    }),

  // Queue endpoint
  getQueue: () => request<Patient[]>('/api/queue'),

  // Resources endpoint
  getResources: () => request<ResourcesResponse & { doctors: Doctor[]; beds: Bed[]; patients?: Patient[] }>('/api/resources'),

  // Assignment & Discharge
  assignNext: () => request<{ assigned: boolean }>('/api/assign_next', { method: 'POST' }),

  dischargePatient: (id: number | string) =>
    request<{ status: string; id: number | string }>(`/discharge/${id}`, {
      method: 'POST',
    }),

  // Simulation controls
  tick: (minutes: number = 1) =>
    request<{ ok: boolean }>('/api/tick', {
      method: 'POST',
      body: JSON.stringify({ minutes }),
    }),

  seed: (n: number = 5) =>
    request<{ seeded: number }>(`/api/seed?n=${n}`, {
      method: 'POST',
    }),

  reset: () =>
    request<{ status: string; message: string }>('/api/reset', {
      method: 'POST',
    }),

  getEvents: () => request<SystemEvent[]>('/api/events'),

  // Add resources
  addDoctor: (name: string, specialty: string = 'General') =>
    request<{ status: string; doctor: Doctor }>('/api/resources/doctor', {
      method: 'POST',
      body: JSON.stringify({ name, specialty }),
    }),

  addBed: (type: string = 'Standard') =>
    request<{ status: string; bed: Bed }>('/api/resources/bed', {
      method: 'POST',
      body: JSON.stringify({ type }),
    }),
};

export default api;
