import type { QueueEntry } from '../../types';
import { minutes } from '../../lib/format';
import ESIBadge from '../patient/ESIBadge';

/** The waiting room in the order patients will be seen. */
export default function TrackBoardTable({ queue, limit }: { queue: QueueEntry[]; limit?: number }) {
  const rows = limit ? queue.slice(0, limit) : queue;
  if (!queue.length) return <p className="px-4 py-8 text-center text-sm text-slate-500">Nobody is waiting. Admit a patient to see them ranked here.</p>;
  return (
    <table className="w-full text-sm">
      <thead>
        <tr className="text-left text-xs text-slate-500 dark:text-slate-400 border-b border-slate-200 dark:border-slate-800">
          <th className="py-2 pl-4 font-medium w-14">Next</th>
          <th className="py-2 font-medium">Patient</th>
          <th className="py-2 font-medium">Triage</th>
          <th className="py-2 font-medium text-right">Waiting</th>
          <th className="py-2 pr-4 font-medium text-right">Priority</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((q) => (
          <tr key={q.id} className="border-b last:border-0 border-slate-100 dark:border-slate-800/60">
            <td className="py-2.5 pl-4 font-mono text-slate-500 tabular-nums">{q.rank}</td>
            <td className="py-2.5 font-medium">{q.name}</td>
            <td className="py-2.5"><ESIBadge esi={q.esi} /></td>
            <td className="py-2.5 text-right tabular-nums">{minutes(q.waited)}</td>
            <td className="py-2.5 pr-4 text-right font-mono tabular-nums">{q.priority}</td>
          </tr>
        ))}
      </tbody>
      {limit && queue.length > limit && (
        <tfoot><tr><td colSpan={5} className="py-2 pl-4 text-xs text-slate-500">and {queue.length - limit} more</td></tr></tfoot>
      )}
    </table>
  );
}
