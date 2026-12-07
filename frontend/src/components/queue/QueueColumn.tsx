import type { ESI, QueueEntry } from '../../types';
import { ESI_LABEL } from '../../lib/format';
import PatientCard from '../patient/PatientCard';

const DOT: Record<ESI, string> = { 1: 'bg-red-600', 2: 'bg-orange-500', 3: 'bg-amber-400', 4: 'bg-green-500', 5: 'bg-blue-500' };

export default function QueueColumn({ esi, entries, maxPriority }: { esi: ESI; entries: QueueEntry[]; maxPriority: number }) {
  return (
    <section className="flex flex-col min-w-0 rounded-xl bg-slate-100/70 dark:bg-slate-900/50 border border-slate-200 dark:border-slate-800">
      <header className="flex items-center justify-between px-3 py-2.5 border-b border-slate-200 dark:border-slate-800">
        <span className="flex items-center gap-2 text-sm font-semibold">
          <span className={`h-2.5 w-2.5 rounded-full ${DOT[esi]}`} />
          ESI {esi}
          <span className="font-normal text-slate-500 dark:text-slate-400">{ESI_LABEL[esi]}</span>
        </span>
        <span className="text-xs font-mono text-slate-500 tabular-nums">{entries.length}</span>
      </header>
      <div className="p-2 space-y-2 overflow-y-auto">
        {entries.length ? entries.map((e) => <PatientCard key={e.id} entry={e} maxPriority={maxPriority} />)
          : <p className="px-2 py-6 text-center text-xs text-slate-400">Nobody waiting</p>}
      </div>
    </section>
  );
}
