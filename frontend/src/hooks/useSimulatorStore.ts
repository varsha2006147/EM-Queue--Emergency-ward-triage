import { create } from 'zustand';
import api from '../lib/api';
import type { ESI, WardState } from '../types';

interface SimulatorState {
  ward: WardState | null;
  error: string | null;
  busy: boolean;

  // Live view and the ward clock
  live: boolean; // poll the API for changes
  clockRunning: boolean; // advance simulated time automatically
  minutesPerSecond: number; // clock speed when running
  darkMode: boolean;

  currentUser: { name: string; email: string } | null;
  setCurrentUser: (user: { name: string; email: string } | null) => void;

  refresh: () => Promise<void>;
  run: (action: () => Promise<unknown>) => Promise<boolean>;
  tick: (minutes?: number) => Promise<void>;
  assignNext: () => Promise<void>;
  seed: (n?: number) => Promise<void>;
  reset: (opts?: { doctors: number; beds: number; policy: 'priority' | 'fifo'; seed_patients: number }) => Promise<void>;
  admit: (p: { name?: string; esi: ESI; est_mins?: number }) => Promise<boolean>;
  discharge: (id: number) => Promise<void>;
  addDoctor: (name?: string) => Promise<void>;
  removeDoctor: (id: number) => Promise<void>;
  addBed: () => Promise<void>;
  removeBed: (id: number) => Promise<void>;

  toggleLive: () => void;
  toggleClock: () => void;
  setSpeed: (m: number) => void;
  toggleDarkMode: () => void;
  clearError: () => void;
}

const savedDark = (() => {
  try {
    return localStorage.getItem('emqueue.dark') === '1';
  } catch {
    return false;
  }
})();
if (savedDark) document.documentElement.classList.add('dark');

export const useSimulatorStore = create<SimulatorState>((set, get) => ({
  ward: null,
  error: null,
  busy: false,
  live: true,
  clockRunning: false,
  minutesPerSecond: 1,
  darkMode: savedDark,

  currentUser: { name: 'Triage desk', email: '' },
  setCurrentUser: (user) => set({ currentUser: user }),

  refresh: async () => {
    try {
      set({ ward: await api.state(), error: null });
    } catch (e) {
      set({ error: (e as Error).message });
    }
  },

  // Every change: call the API, then reload the whole ward so every screen agrees.
  run: async (action) => {
    set({ busy: true });
    try {
      await action();
      set({ ward: await api.state(), error: null });
      return true;
    } catch (e) {
      set({ error: (e as Error).message });
      return false;
    } finally {
      set({ busy: false });
    }
  },

  tick: async (minutes = 1) => void (await get().run(() => api.tick(minutes))),
  assignNext: async () => void (await get().run(() => api.assignNext())),
  seed: async (n = 5) => void (await get().run(() => api.seed(n))),
  reset: async (opts) => void (await get().run(() => api.reset(opts))),
  admit: (p) => get().run(() => api.admit(p)),
  discharge: async (id) => void (await get().run(() => api.discharge(id))),
  addDoctor: async (name) => void (await get().run(() => api.addDoctor(name))),
  removeDoctor: async (id) => void (await get().run(() => api.removeDoctor(id))),
  addBed: async () => void (await get().run(() => api.addBed())),
  removeBed: async (id) => void (await get().run(() => api.removeBed(id))),

  toggleLive: () => set({ live: !get().live }),
  toggleClock: () => set({ clockRunning: !get().clockRunning }),
  setSpeed: (m) => set({ minutesPerSecond: m }),
  toggleDarkMode: () => {
    const dark = !get().darkMode;
    document.documentElement.classList.toggle('dark', dark);
    try {
      localStorage.setItem('emqueue.dark', dark ? '1' : '0');
    } catch {
      /* ignore */
    }
    set({ darkMode: dark });
  },
  clearError: () => set({ error: null }),
}));
