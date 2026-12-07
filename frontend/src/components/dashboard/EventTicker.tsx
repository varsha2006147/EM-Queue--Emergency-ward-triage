import type { WardEvent } from '../../types';
import { wardClock } from '../../lib/format';
import ESIBadge from '../patient/ESIBadge';

const VERB = { ARRIVAL: 'arrived', ASSIGNED: 'seen by', DISCHARGED: 'discharged' } as const;

export default function EventTicker({ events, limit = 12 }: { events: WardEvent[]; limit?: number }) {
  if (!events.length) return <p className="px-4 py-6 text-sm text-slate-500">No activity yet.</p>;
  return (
    <ol className="divide-y divide-slate-100 dark:divide-slate-800/60">
      {events.slice(0, limit).map((e, i) => (
        <li key={`${e.t}-${e.patient_id}-${e.type}-${i}`} className="flex items-center gap-3 px-4 py-2 text-sm">
          <span className="font-mono text-xs text-slate-500 tabular-nums w-11 shrink-0">{wardClock(e.t)}</span>
          {e.esi && <ESIBadge esi={e.esi} />}
          <span className="truncate">
            <strong className="font-medium">{e.patient_name ?? `Patient ${e.patient_id}`}</strong>{' '}
            <span className="text-slate-500 dark:text-slate-400">
              {e.type === 'ASSIGNED' ? `${VERB.ASSIGNED} ${e.details.replace('Doctor ', 'doctor ').replace('Bed ', 'bed ')}` : VERB[e.type]}
            </span>
          </span>
        </li>
      ))}
    </ol>
  );
}
