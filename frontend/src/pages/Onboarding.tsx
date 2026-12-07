import { useState } from 'react';
import { useSimulatorStore } from '../hooks/useSimulatorStore';
import type { ESI } from '../types';
import { ESI_LABEL, ESI_COLOR } from '../lib/format';
import Panel, { Loading, PageHeader } from '../components/common/Panel';

export default function Onboarding() {
  const ward = useSimulatorStore((s) => s.ward);
  const [a, setA] = useState({ esi: 4 as ESI, waited: 60 });
  const [b, setB] = useState({ esi: 2 as ESI, waited: 0 });
  if (!ward) return <Loading />;
  const w = (e: ESI) => ward.weights[String(6 - e)] ?? 0;
  const k = ward.aging_per_minute;
  const score = (p: { esi: ESI; waited: number }) => w(p.esi) + k * p.waited;
  const first = score(a) >= score(b) ? 'A' : 'B';
  // Minutes an ESI 5 patient must wait to outrank a fresh ESI 1 arrival
  const catchUp = k ? Math.ceil((w(1) - w(5)) / k) : null;

  const Patient = ({ label, p, set }: { label: string; p: { esi: ESI; waited: number }; set: (p: { esi: ESI; waited: number }) => void }) => (
    <div className={`rounded-xl border p-4 space-y-3 ${first === label ? 'border-[#0F6E56] ring-1 ring-[#0F6E56]' : 'border-slate-200 dark:border-slate-800'}`}>
      <div className="flex items-center justify-between"><p className="font-medium">Patient {label}</p>{first === label && <span className="text-xs font-medium text-[#0F6E56] dark:text-teal-400">Seen first</span>}</div>
      <label className="block text-xs text-slate-500 space-y-1"><span>Triage level</span>
        <select value={p.esi} onChange={(e) => set({ ...p, esi: Number(e.target.value) as ESI })}
          className="w-full h-9 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-2 text-sm text-slate-900 dark:text-slate-100">
          {([1, 2, 3, 4, 5] as ESI[]).map((e) => <option key={e} value={e}>ESI {e}, {ESI_LABEL[e]}</option>)}
        </select></label>
      <label className="block text-xs text-slate-500 space-y-1"><span>Waited {p.waited} min</span>
        <input type="range" min={0} max={240} value={p.waited} onChange={(e) => set({ ...p, waited: Number(e.target.value) })} className="w-full accent-[#0F6E56]" /></label>
      <p className="font-mono text-sm tabular-nums">{w(p.esi)} + {k} × {p.waited} = <strong>{score(p).toFixed(1)}</strong></p>
    </div>
  );

  return (
    <div className="space-y-5 max-w-4xl">
      <PageHeader title="How triage works" sub="The queue is not first come, first served. It is ranked by how sick someone is, and nobody is left waiting forever." />

      <Panel title="The five triage levels">
        <p className="text-sm text-slate-600 dark:text-slate-400">Patients are graded on the Emergency Severity Index when they arrive. ESI 1 needs a doctor immediately; ESI 5 could safely wait.</p>
        <ul className="mt-4 grid sm:grid-cols-5 gap-2">
          {([1, 2, 3, 4, 5] as ESI[]).map((e) => (
            <li key={e} className="rounded-lg border border-slate-200 dark:border-slate-800 p-3">
              <span className="flex items-center gap-2 text-sm font-semibold"><span className="h-2.5 w-2.5 rounded-full" style={{ background: ESI_COLOR[e] }} />ESI {e}</span>
              <p className="mt-1 text-xs text-slate-500">{ESI_LABEL[e]}</p>
              <p className="mt-2 font-mono text-xs tabular-nums">starts at {w(e)}</p>
            </li>
          ))}
        </ul>
      </Panel>

      <Panel title="The score">
        <p className="font-mono text-base">score = level weight + {k} × minutes waited</p>
        <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
          Highest score is seen next. The weight puts sicker patients ahead; the second part, called aging, adds {k} point{k === 1 ? '' : 's'} for every minute in the waiting room so a minor case keeps climbing.
          {catchUp != null && <> An ESI 5 patient overtakes a brand-new ESI 1 arrival after {catchUp} minutes, which is why critical patients should never be left in the queue that long.</>}
        </p>
        <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
          Scores are recomputed every time a doctor and bed become free. Patients are kept in a binary heap, so finding the next one is fast however full the ward gets.
        </p>
      </Panel>

      <Panel title="Try it">
        <div className="grid sm:grid-cols-2 gap-4">
          <Patient label="A" p={a} set={setA} />
          <Patient label="B" p={b} set={setB} />
        </div>
      </Panel>
    </div>
  );
}
