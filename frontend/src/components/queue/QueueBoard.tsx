import type { ESI, QueueEntry } from '../../types';
import QueueColumn from './QueueColumn';

/** The waiting room split by triage level. The rank on each card is the global order. */
export default function QueueBoard({ queue }: { queue: QueueEntry[] }) {
  const max = Math.max(1, ...queue.map((q) => q.priority));
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 xl:grid-cols-5 gap-3">
      {([1, 2, 3, 4, 5] as ESI[]).map((esi) => (
        <QueueColumn key={esi} esi={esi} entries={queue.filter((q) => q.esi === esi)} maxPriority={max} />
      ))}
    </div>
  );
}
