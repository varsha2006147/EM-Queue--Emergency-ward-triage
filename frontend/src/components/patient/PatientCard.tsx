import type { QueueEntry } from '../../types';
import { minutes } from '../../lib/format';
import ESIBadge from './ESIBadge';

/** A waiting patient in the queue board. */
export default function PatientCard({ entry, maxPriority }: { entry: QueueEntry; maxPriority: number }) {
  const share = maxPriority > 0 ? Math.max(4, (entry.priority / maxPriority) * 100) : 0;
  return (
    <article className="rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-3 space-y-2">
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs font-mono text-slate-500 tabular-nums">#{entry.rank} in line</span>
        <ESIBadge esi={entry.esi} />
      </div>
      <p className="font-medium text-sm truncate" title={entry.name}>{entry.name}</p>
      <div className="flex justify-between text-xs text-slate-500 dark:text-slate-400 tabular-nums">
        <span>Waiting {minutes(entry.waited)}</span>
        <span>Priority {entry.priority}</span>
      </div>
      <div className="h-1 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden" aria-hidden="true">
        <div className="h-full bg-slate-400 dark:bg-slate-500" style={{ width: `${share}%` }} />
      </div>
    </article>
  );
}
