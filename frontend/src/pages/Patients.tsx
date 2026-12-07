import { useMemo, useState } from 'react';
import { Search } from 'lucide-react';
import { useSimulatorStore } from '../hooks/useSimulatorStore';
import type { PatientStatus } from '../types';
import { minutes, wardClock } from '../lib/format';
import ESIBadge from '../components/patient/ESIBadge';
import { Input } from '../components/ui/input';
import Panel, { Loading, PageHeader } from '../components/common/Panel';

const STATUS: Record<PatientStatus, string> = { QUEUED: 'Waiting', IN_TREATMENT: 'In treatment', DISCHARGED: 'Discharged' };
const STATUS_STYLE: Record<PatientStatus, string> = {
  QUEUED: 'bg-amber-50 text-amber-800 dark:bg-amber-950 dark:text-amber-300',
  IN_TREATMENT: 'bg-teal-50 text-[#0F6E56] dark:bg-teal-950 dark:text-teal-300',
  DISCHARGED: 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400',
};

export default function Patients() {
  const ward = useSimulatorStore((s) => s.ward);
  const discharge = useSimulatorStore((s) => s.discharge);
  const [filter, setFilter] = useState<'ALL' | PatientStatus>('ALL');
  const [q, setQ] = useState('');

  const rows = useMemo(() => {
    if (!ward) return [];
    const needle = q.trim().toLowerCase();
    return [...ward.patients]
      .filter((p) => filter === 'ALL' || p.status === filter)
      .filter((p) => !needle || p.name.toLowerCase().includes(needle) || String(p.id) === needle)
      .sort((a, b) => b.arrived_at - a.arrived_at || b.id - a.id);
  }, [ward, filter, q]);

  if (!ward) return <Loading />;
  const count = (s: PatientStatus) => ward.patients.filter((p) => p.status === s).length;

  return (
    <div className="space-y-5">
      <PageHeader title="Patients" sub="Everyone who has come through the ward this shift. Wait is the time from arrival until a doctor and bed were free." />
      <Panel title={`${rows.length} shown`} flush action={
        <div className="flex flex-wrap items-center gap-2">
          <div className="relative">
            <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-slate-400" />
            <Input aria-label="Search patients" placeholder="Name or ID" value={q} onChange={(e) => setQ(e.target.value)} className="pl-8 w-44" />
          </div>
          <div className="inline-flex rounded-lg bg-slate-100 dark:bg-slate-800 p-1 text-xs">
            {(['ALL', 'QUEUED', 'IN_TREATMENT', 'DISCHARGED'] as const).map((s) => (
              <button key={s} onClick={() => setFilter(s)} aria-pressed={filter === s}
                className={`px-2.5 py-1 rounded-md ${filter === s ? 'bg-white dark:bg-slate-950 shadow-sm font-medium' : 'text-slate-500'}`}>
                {s === 'ALL' ? `All ${ward.patients.length}` : `${STATUS[s]} ${count(s)}`}
              </button>
            ))}
          </div>
        </div>
      }>
        {rows.length ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs text-slate-500 dark:text-slate-400 border-b border-slate-200 dark:border-slate-800">
                  <th className="py-2 pl-4 font-medium">ID</th>
                  <th className="py-2 font-medium">Patient</th>
                  <th className="py-2 font-medium">Triage</th>
                  <th className="py-2 font-medium">Status</th>
                  <th className="py-2 font-medium">Arrived</th>
                  <th className="py-2 font-medium text-right">Wait</th>
                  <th className="py-2 pr-4 font-medium text-right"><span className="sr-only">Actions</span></th>
                </tr>
              </thead>
              <tbody>
                {rows.map((p) => (
                  <tr key={p.id} className="border-b last:border-0 border-slate-100 dark:border-slate-800/70">
                    <td className="py-2.5 pl-4 font-mono text-xs text-slate-500 tabular-nums">#{p.id}</td>
                    <td className="py-2.5 font-medium">{p.name}</td>
                    <td className="py-2.5"><ESIBadge esi={p.esi} showLabel /></td>
                    <td className="py-2.5"><span className={`rounded-md px-2 py-0.5 text-xs font-medium ${STATUS_STYLE[p.status]}`}>{STATUS[p.status]}</span></td>
                    <td className="py-2.5 font-mono text-xs tabular-nums">{wardClock(p.arrived_at)}</td>
                    <td className="py-2.5 text-right tabular-nums">{minutes(p.waited)}</td>
                    <td className="py-2.5 pr-4 text-right">
                      {p.status === 'IN_TREATMENT' && (
                        <button onClick={() => discharge(p.id)} className="text-xs font-medium text-[#0F6E56] dark:text-teal-400 hover:underline">Discharge</button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : <p className="py-12 text-center text-sm text-slate-500">No patients match. Clear the search or pick another status.</p>}
      </Panel>
    </div>
  );
}
