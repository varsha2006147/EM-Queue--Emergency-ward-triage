import { useState } from 'react';
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { useSimulatorStore } from '../hooks/useSimulatorStore';
import api from '../lib/api';
import type { Comparison, ESI } from '../types';
import { ESI_LABEL, minutes } from '../lib/format';
import WaitTimeChart from '../components/charts/WaitTimeChart';
import UtilizationChart from '../components/charts/UtilizationChart';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import Panel, { Loading, PageHeader } from '../components/common/Panel';

const FIELDS = [
  { key: 'duration_minutes', label: 'Shift length (min)', min: 60, max: 1440 },
  { key: 'arrivals_per_hour', label: 'Arrivals per hour', min: 1, max: 30 },
  { key: 'doctors', label: 'Doctors', min: 1, max: 20 },
  { key: 'beds', label: 'Beds', min: 1, max: 40 },
  { key: 'seed', label: 'Random seed', min: 0, max: 99999 },
] as const;
type Settings = Record<(typeof FIELDS)[number]['key'], number>;

function Compare() {
  const [form, setForm] = useState<Settings>({ duration_minutes: 480, arrivals_per_hour: 8, doctors: 3, beds: 4, seed: 42 });
  const [result, setResult] = useState<Comparison | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);

  const run = async (e: React.FormEvent) => {
    e.preventDefault();
    setRunning(true);
    setError(null);
    try { setResult(await api.compare(form)); } catch (err) { setError((err as Error).message); } finally { setRunning(false); }
  };

  const rows = result ? ([1, 2, 3, 4, 5] as ESI[]).map((e) => ({
    esi: `ESI ${e}`,
    Triage: result.priority.by_esi[e]?.avg_wait ?? 0,
    'First come': result.fifo.by_esi[e]?.avg_wait ?? 0,
  })) : [];
  const crit = (p: 'priority' | 'fifo') => result?.[p].by_esi[1]?.avg_wait;

  return (
    <Panel title="Triage vs first come, first served">
      <p className="text-sm text-slate-600 dark:text-slate-400 max-w-3xl">
        Runs the same stream of patients through the ward twice: once ranked by triage, once in arrival order.
        The ward you are working in is not touched. Same seed, same patients.
      </p>
      <form onSubmit={run} className="mt-4 grid grid-cols-2 md:grid-cols-6 gap-3 items-end">
        {FIELDS.map((f) => (
          <label key={f.key} className="text-xs text-slate-500 dark:text-slate-400 space-y-1">
            <span>{f.label}</span>
            <Input type="number" min={f.min} max={f.max} value={form[f.key]}
              onChange={(e) => setForm({ ...form, [f.key]: Number(e.target.value) })} />
          </label>
        ))}
        <Button type="submit" disabled={running}>{running ? 'Running…' : 'Run comparison'}</Button>
      </form>
      {error && <p role="alert" className="mt-3 text-sm text-red-600">{error}</p>}
      {result && (
        <div className="mt-6 grid gap-6 lg:grid-cols-5">
          <div className="lg:col-span-2 space-y-4">
            <p className="text-sm">
              {result.patients} patients over {minutes(result.settings.duration_minutes)}.
              {crit('priority') != null && crit('fifo') != null && (
                <> The most critical patients waited <strong className="tabular-nums">{minutes(crit('priority'))}</strong> with triage
                  and <strong className="tabular-nums">{minutes(crit('fifo'))}</strong> in arrival order.</>
              )}
            </p>
            <table className="w-full text-sm">
              <thead><tr className="text-left text-xs text-slate-500 border-b border-slate-200 dark:border-slate-800">
                <th className="py-2 font-medium" /><th className="py-2 font-medium text-right">Triage</th><th className="py-2 font-medium text-right">First come</th>
              </tr></thead>
              <tbody className="tabular-nums">
                <tr className="border-b border-slate-100 dark:border-slate-800"><td className="py-2">Patients seen</td><td className="text-right">{result.priority.seen}</td><td className="text-right">{result.fifo.seen}</td></tr>
                <tr className="border-b border-slate-100 dark:border-slate-800"><td className="py-2">Average wait, everyone</td><td className="text-right">{minutes(result.priority.avg_wait)}</td><td className="text-right">{minutes(result.fifo.avg_wait)}</td></tr>
                <tr><td className="py-2">Longest wait</td><td className="text-right">{minutes(result.priority.max_wait)}</td><td className="text-right">{minutes(result.fifo.max_wait)}</td></tr>
              </tbody>
            </table>
            <p className="text-xs text-slate-500">Triage makes the sickest wait less and the least sick wait more. Aging stops anyone waiting forever.</p>
          </div>
          <div className="lg:col-span-3">
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: -12 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" strokeOpacity={0.1} />
                <XAxis dataKey="esi" tickLine={false} axisLine={false} fontSize={12} />
                <YAxis tickLine={false} axisLine={false} fontSize={12} unit=" m" />
                <Tooltip formatter={(v) => `${v} min`} labelFormatter={(l) => `${l}, ${ESI_LABEL[Number(String(l).slice(4)) as ESI]}`} cursor={{ fillOpacity: 0.05 }} />
                <Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="Triage" fill="#0F6E56" radius={[4, 4, 0, 0]} />
                <Bar dataKey="First come" fill="#94a3b8" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </Panel>
  );
}

export default function Reports() {
  const ward = useSimulatorStore((s) => s.ward);
  if (!ward) return <Loading />;
  const rows = ([1, 2, 3, 4, 5] as ESI[]).map((e) => ({ e, ...(ward.wait_by_esi[e] ?? { seen: 0, avg_wait: null, max_wait: null }) }));
  return (
    <div className="space-y-5">
      <PageHeader title="Reports" sub="How long patients waited this shift, and what would happen with a different way of ordering the queue." />
      <div className="grid gap-5 lg:grid-cols-2">
        <Panel title="Average wait by triage level"><WaitTimeChart byEsi={ward.wait_by_esi} height={240} /></Panel>
        <Panel title="Waiting vs in treatment">
          {ward.timeline.length > 1 ? <UtilizationChart data={ward.timeline} height={240} /> : <p className="py-20 text-center text-sm text-slate-500">Run the clock to draw the ward over time.</p>}
        </Panel>
      </div>
      <Panel title="Waits this shift" flush>
        <table className="w-full text-sm">
          <thead><tr className="text-left text-xs text-slate-500 border-b border-slate-200 dark:border-slate-800">
            <th className="py-2 pl-4 font-medium">Triage level</th><th className="py-2 font-medium text-right">Seen</th>
            <th className="py-2 font-medium text-right">Average wait</th><th className="py-2 pr-4 font-medium text-right">Longest wait</th>
          </tr></thead>
          <tbody className="tabular-nums">
            {rows.map((r) => (
              <tr key={r.e} className="border-b last:border-0 border-slate-100 dark:border-slate-800">
                <td className="py-2 pl-4">ESI {r.e} <span className="text-slate-500">{ESI_LABEL[r.e]}</span></td>
                <td className="text-right">{r.seen}</td><td className="text-right">{minutes(r.avg_wait)}</td><td className="pr-4 text-right">{minutes(r.max_wait)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Panel>
      <Compare />
    </div>
  );
}
