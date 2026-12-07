import { useState } from 'react';
import { useSimulatorStore } from '../hooks/useSimulatorStore';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select } from '../components/ui/select';
import Panel, { Loading, PageHeader } from '../components/common/Panel';

function Toggle({ on, onClick, label }: { on: boolean; onClick: () => void; label: string }) {
  return (
    <button role="switch" aria-checked={on} aria-label={label} onClick={onClick}
      className={`relative h-6 w-11 rounded-full transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0F6E56] ${on ? 'bg-[#0F6E56]' : 'bg-slate-300 dark:bg-slate-700'}`}>
      <span className={`absolute top-0.5 h-5 w-5 rounded-full bg-white shadow transition-transform ${on ? 'translate-x-5' : 'translate-x-0.5'}`} />
    </button>
  );
}

function Row({ title, sub, children }: { title: string; sub: string; children: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between gap-6 py-3 first:pt-0 last:pb-0">
      <div><p className="text-sm font-medium">{title}</p><p className="text-xs text-slate-500 dark:text-slate-400">{sub}</p></div>
      {children}
    </div>
  );
}

export default function Settings() {
  const s = useSimulatorStore();
  const ward = s.ward;
  const [form, setForm] = useState({ doctors: 3, beds: 4, policy: 'priority' as 'priority' | 'fifo', seed_patients: 0 });
  const [seedN, setSeedN] = useState(5);
  const [confirm, setConfirm] = useState(false);
  if (!ward) return <Loading />;

  return (
    <div className="space-y-5 max-w-3xl">
      <PageHeader title="Settings" sub="Simulation controls. Nothing here is a real hospital setting." />

      <Panel title="Clock and display">
        <div className="divide-y divide-slate-100 dark:divide-slate-800">
          <Row title="Run the ward clock" sub="Time moves on its own and patients finish treatment."><Toggle on={s.clockRunning} onClick={s.toggleClock} label="Run the ward clock" /></Row>
          <Row title="Clock speed" sub="Simulated minutes per real second.">
            <Select aria-label="Clock speed" value={s.minutesPerSecond} onChange={(e) => s.setSpeed(Number(e.target.value))} className="w-28">
              {[1, 2, 5, 10].map((v) => <option key={v} value={v}>{v} min/s</option>)}
            </Select>
          </Row>
          <Row title="Live updates" sub="Check the server every 2 seconds for changes made elsewhere."><Toggle on={s.live} onClick={s.toggleLive} label="Live updates" /></Row>
          <Row title="Dark mode" sub="Easier on the eyes on a night shift."><Toggle on={s.darkMode} onClick={s.toggleDarkMode} label="Dark mode" /></Row>
        </div>
      </Panel>

      <Panel title="Add sample patients">
        <div className="flex items-end gap-3">
          <label className="text-xs text-slate-500 space-y-1"><span>How many</span>
            <Input type="number" min={1} max={50} value={seedN} onChange={(e) => setSeedN(Number(e.target.value))} className="w-24" /></label>
          <Button variant="outline" onClick={() => s.seed(seedN)}>Add {seedN} patients</Button>
          <p className="text-xs text-slate-500 pb-2">Random names and triage levels, admitted now.</p>
        </div>
      </Panel>

      <Panel title="Start a new shift">
        <p className="text-sm text-slate-600 dark:text-slate-400">Clears every patient and event and sets the clock to 00:00. Currently: {ward.policy === 'priority' ? 'triage order' : 'arrival order'}, saved in {ward.storage === 'mysql' ? 'MySQL' : 'memory only'}.</p>
        <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-3">
          <label className="text-xs text-slate-500 space-y-1"><span>Doctors</span><Input type="number" min={1} max={20} value={form.doctors} onChange={(e) => setForm({ ...form, doctors: Number(e.target.value) })} /></label>
          <label className="text-xs text-slate-500 space-y-1"><span>Beds</span><Input type="number" min={1} max={40} value={form.beds} onChange={(e) => setForm({ ...form, beds: Number(e.target.value) })} /></label>
          <label className="text-xs text-slate-500 space-y-1"><span>Queue order</span>
            <Select value={form.policy} onChange={(e) => setForm({ ...form, policy: e.target.value as 'priority' | 'fifo' })}>
              <option value="priority">Triage</option><option value="fifo">First come, first served</option>
            </Select></label>
          <label className="text-xs text-slate-500 space-y-1"><span>Sample patients</span><Input type="number" min={0} max={50} value={form.seed_patients} onChange={(e) => setForm({ ...form, seed_patients: Number(e.target.value) })} /></label>
        </div>
        <div className="mt-4 flex items-center gap-3">
          {confirm ? (<>
            <Button variant="destructive" onClick={async () => { await s.reset(form); setConfirm(false); }}>Clear and start shift</Button>
            <Button variant="ghost" onClick={() => setConfirm(false)}>Keep current shift</Button>
          </>) : <Button variant="outline" onClick={() => setConfirm(true)}>Start new shift</Button>}
        </div>
      </Panel>
    </div>
  );
}
