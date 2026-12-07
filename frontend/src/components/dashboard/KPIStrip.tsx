import type { Metrics } from '../../types';
import { minutes } from '../../lib/format';

function Kpi({ label, value, sub, alert }: { label: string; value: string; sub?: string; alert?: boolean }) {
  return (
    <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4">
      <p className="text-xs text-slate-500 dark:text-slate-400">{label}</p>
      <p className={`mt-1 text-2xl font-semibold tabular-nums ${alert ? 'text-red-600 dark:text-red-400' : ''}`}>{value}</p>
      {sub && <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400 tabular-nums">{sub}</p>}
    </div>
  );
}

export default function KPIStrip({ m }: { m: Metrics }) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
      <Kpi label="Waiting" value={String(m.waiting)} sub={m.critical_waiting ? `${m.critical_waiting} critical` : 'none critical'} alert={m.critical_waiting > 0} />
      <Kpi label="In treatment" value={String(m.in_treatment)} sub={`${m.served} discharged`} />
      <Kpi label="Average wait" value={minutes(m.avg_wait)} sub="arrival to doctor" />
      <Kpi label="Longest waiting now" value={minutes(m.longest_waiting_now)} sub={`worst so far ${minutes(m.max_wait)}`} />
      <Kpi label="Doctors busy" value={`${m.doctors_busy} / ${m.doctors_total}`} sub={`${Math.round((m.doctors_busy / Math.max(1, m.doctors_total)) * 100)}% utilised`} />
      <Kpi label="Beds occupied" value={`${m.beds_occupied} / ${m.beds_total}`} sub={`${m.beds_total - m.beds_occupied} free`} />
    </div>
  );
}
