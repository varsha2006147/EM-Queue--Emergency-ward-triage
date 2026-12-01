import { create } from 'zustand';
import type { Patient, Doctor, Bed, SystemEvent } from '../types';
import api from '../lib/api';

interface SimulatorState {
  darkMode: boolean;
  autoPolling: boolean;
  pollingInterval: number; // in ms
  patients: Patient[];
  queue: Patient[];
  doctors: Doctor[];
  beds: Bed[];
  events: SystemEvent[];
  isLoading: boolean;
  error: string | null;

  currentUser: { name: string; email: string } | null;
  setCurrentUser: (user: { name: string; email: string } | null) => void;

  // Actions
  toggleDarkMode: () => void;
  toggleAutoPolling: () => void;
  fetchData: () => Promise<void>;
  tick: (minutes?: number) => Promise<void>;
  assignNext: () => Promise<void>;
  discharge: (id: number) => Promise<void>;
  seed: (n?: number) => Promise<void>;
  reset: () => Promise<void>;
  admitPatient: (name: string, severity: number) => Promise<void>;
  quickAdmitLevel1: () => Promise<void>;
}

export const useSimulatorStore = create<SimulatorState>((set, get) => ({
  darkMode: false,
  autoPolling: true,
  pollingInterval: 3000,
  patients: [],
  queue: [],
  doctors: [],
  beds: [],
  events: [],
  isLoading: false,
  error: null,
  currentUser: { name: 'Dr. Sarah Jenkins', email: 's.jenkins@generalhospital.org' },
  setCurrentUser: (user) => set({ currentUser: user }),

  toggleDarkMode: () => {
    const newDarkMode = !get().darkMode;
    set({ darkMode: newDarkMode });
    if (newDarkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  },

  toggleAutoPolling: () => set({ autoPolling: !get().autoPolling }),

  fetchData: async () => {
    try {
      set({ isLoading: true, error: null });
      const [patients, queue, resources, events] = await Promise.all([
        api.getPatients().catch(() => []),
        api.getQueue().catch(() => []),
        api.getResources().catch(() => ({ doctors: [], beds: [] })),
        api.getEvents().catch(() => []),
      ]);

      set({
        patients,
        queue,
        doctors: resources.doctors || [],
        beds: resources.beds || [],
        events,
        isLoading: false,
      });
    } catch (err: any) {
      set({ error: err.message || 'Failed to fetch simulator data', isLoading: false });
    }
  },

  tick: async (minutes = 1) => {
    try {
      await api.tick(minutes);
      await get().fetchData();
    } catch (err: any) {
      set({ error: err.message });
    }
  },

  assignNext: async () => {
    try {
      await api.assignNext();
      await get().fetchData();
    } catch (err: any) {
      set({ error: err.message });
    }
  },

  discharge: async (id: number) => {
    try {
      await api.dischargePatient(id);
      await get().fetchData();
    } catch (err: any) {
      set({ error: err.message });
    }
  },

  seed: async (n = 5) => {
    try {
      await api.seed(n);
      await get().fetchData();
    } catch (err: any) {
      set({ error: err.message });
    }
  },

  reset: async () => {
    try {
      await api.reset();
      await get().fetchData();
    } catch (err: any) {
      set({ error: err.message });
    }
  },

  admitPatient: async (name: string, severity: number) => {
    try {
      await api.admitPatient({ name, severity });
      await get().fetchData();
    } catch (err: any) {
      set({ error: err.message });
    }
  },

  quickAdmitLevel1: async () => {
    try {
      await api.quickAdmitLevel1();
      await get().fetchData();
    } catch (err: any) {
      set({ error: err.message });
    }
  },
}));
