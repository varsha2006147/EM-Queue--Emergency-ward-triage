export interface Patient {
  id: number;
  name: string;
  severity: 1 | 2 | 3 | 4 | 5;
  arrived_at: number;
  status: "QUEUED" | "IN_TREATMENT" | "DISCHARGED";
  treatment_remaining: number;
}

export interface Doctor {
  id: number;
  name: string;
  busy: boolean;
  current_patient_id: number | null;
}

export interface Bed {
  id: number;
  occupied: boolean;
  current_patient_id: number | null;
}

export interface SystemEvent {
  timestamp: number;
  event_type: "ARRIVAL" | "ASSIGNED" | "DISCHARGED";
  patient_id: number;
  details: string;
}

export interface ResourcesResponse {
  doctors: Doctor[];
  beds: Bed[];
  metrics?: {
    active_doctors?: number;
    occupied_beds?: number;
    queued_patients?: number;
    avg_wait_time?: number;
  };
}
