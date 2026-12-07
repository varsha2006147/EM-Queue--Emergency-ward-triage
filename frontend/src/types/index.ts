// Shapes returned by the EM-Queue API (GET /api/state and friends).
// ESI = Emergency Severity Index: 1 is the most critical, 5 the least.

export type ESI = 1 | 2 | 3 | 4 | 5;
export type PatientStatus = 'QUEUED' | 'IN_TREATMENT' | 'DISCHARGED';

export interface Patient {
  id: number;
  name: string;
  esi: ESI;
  severity: number; // internal scale, 5 = most severe (ESI = 6 - severity)
  status: PatientStatus;
  arrived_at: number;
  assigned_at: number | null;
  discharged_at: number | null;
  waited: number; // minutes in the waiting room (so far, or until assigned)
  treatment_remaining: number;
}

export interface QueueEntry {
  id: number;
  name: string;
  esi: ESI;
  priority: number;
  waited: number;
  arrived_at: number;
  rank: number;
  est_mins: number;
}

export interface Occupant {
  id: number;
  name: string;
  esi: ESI;
  remaining: number;
}

export interface Doctor {
  id: number;
  name: string;
  busy: boolean;
  patient: Occupant | null;
}

export interface Bed {
  id: number;
  occupied: boolean;
  patient: Occupant | null;
}

export interface WardEvent {
  t: number;
  type: 'ARRIVAL' | 'ASSIGNED' | 'DISCHARGED';
  patient_id: number;
  patient_name: string | null;
  esi: ESI | null;
  details: string;
}

export interface Metrics {
  waiting: number;
  critical_waiting: number;
  in_treatment: number;
  served: number;
  arrivals: number;
  avg_wait: number;
  max_wait: number;
  longest_waiting_now: number;
  doctors_busy: number;
  doctors_total: number;
  beds_occupied: number;
  beds_total: number;
}

export interface EsiWait {
  seen: number;
  avg_wait: number | null;
  max_wait: number | null;
}

export interface WardState {
  time: number;
  policy: 'priority' | 'fifo';
  storage: 'mysql' | 'memory';
  metrics: Metrics;
  queue: QueueEntry[];
  patients: Patient[];
  doctors: Doctor[];
  beds: Bed[];
  events: WardEvent[];
  wait_by_esi: Record<string, EsiWait>;
  timeline: { t: number; waiting: number; in_treatment: number }[];
  weights: Record<string, number>;
  aging_per_minute: number;
}

export interface PolicyResult {
  policy: 'priority' | 'fifo';
  seen: number;
  avg_wait: number;
  max_wait: number;
  by_esi: Record<string, EsiWait>;
}

export interface Comparison {
  patients: number;
  settings: { duration_minutes: number; arrivals_per_hour: number; doctors: number; beds: number; seed: number };
  priority: PolicyResult;
  fifo: PolicyResult;
}
