import { useState } from 'react';
import { useSimulatorStore } from '../hooks/useSimulatorStore';
import QueueBoard from '../components/queue/QueueBoard';
import TrackBoardTable from '../components/dashboard/TrackBoardTable';
import Panel, { Loading, PageHeader } from '../components/common/Panel';

export default function Queue() {
  const ward = useSimulatorStore((s) => s.ward);
  const [view, setView] = useState<'board' | 'list'>('board');
  if (!ward) return <Loading />;
  const free = ward.metrics.doctors_total - ward.metrics.doctors_busy;
  const beds = ward.metrics.beds_total - ward.metrics.beds_occupied;
  return (
    <div className="space-y-5">
      <PageHeader title="Waiting room"
        sub={`${ward.queue.length} waiting. ${free} doctor${free === 1 ? '' : 's'} and ${beds} bed${beds === 1 ? '' : 's'} free. The number on each card is the order they will be seen in.`}>
        <div role="tablist" className="inline-flex rounded-lg bg-slate-100 dark:bg-slate-800 p-1 text-sm">
          {(['board', 'list'] as const).map((v) => (
            <button key={v} role="tab" aria-selected={view === v} onClick={() => setView(v)}
              className={`px-3 py-1 rounded-md ${view === v ? 'bg-white dark:bg-slate-950 shadow-sm font-medium' : 'text-slate-500'}`}>
              {v === 'board' ? 'By triage level' : 'In order'}
            </button>
          ))}
        </div>
      </PageHeader>
      {view === 'board' ? <QueueBoard queue={ward.queue} /> : (
        <Panel title="Queue in order" flush><TrackBoardTable queue={ward.queue} /></Panel>
      )}
    </div>
  );
}
