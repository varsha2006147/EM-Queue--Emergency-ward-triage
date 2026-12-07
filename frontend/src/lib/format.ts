import type { ESI } from '../types';

/** Simulated minutes as a ward clock, e.g. 135 -> "02:15". */
export const wardClock = (m: number) => `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`;

/** "4 min", "1 h 05 min" */
export function minutes(m: number | null | undefined) {
  if (m == null) return '–';
  const v = Math.round(m);
  if (v < 60) return `${v} min`;
  return `${Math.floor(v / 60)} h ${String(v % 60).padStart(2, '0')} min`;
}

export const ESI_LABEL: Record<ESI, string> = {
  1: 'Resuscitation',
  2: 'Emergent',
  3: 'Urgent',
  4: 'Less urgent',
  5: 'Non-urgent',
};

export const ESI_COLOR: Record<ESI, string> = {
  1: '#dc2626',
  2: '#f97316',
  3: '#eab308',
  4: '#22c55e',
  5: '#3b82f6',
};
