import { BedDouble } from 'lucide-react';
import type { Bed } from '../../types';
import { minutes } from '../../lib/format';
import ESIBadge from '../patient/ESIBadge';

export default function BedTile({ bed, onDischarge, compact }: {
  bed: Bed; onDischarge?: (patientId: number) => void; compact?: boolean;
}) {
  const p = bed.patient;
  return (
    <div className={`rounded-xl border p-3 ${p ? 'border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900' : 'border-dashed border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950'}`}>
      <div className="flex items-center justify-between">
        <span className="flex items-center gap-1.5 text-xs font-medium text-slate-500 dark:text-slate-400">
          <BedDouble className="h-3.5 w-3.5" /> Bed {bed.id}
        </span>
        {p ? <ESIBadge esi={p.esi} /> : <span className="text-xs text-[#0F6E56] dark:text-teal-400 font-medium">Free</span>}
      </div>
      {p ? (
        <div className="mt-2 space-y-1">
          <p className="text-sm font-medium truncate">{p.name}</p>
          {!compact && <p className="text-xs text-slate-500 tabular-nums">about {minutes(p.remaining)} left</p>}
          {onDischarge && !compact && (
            <button onClick={() => onDischarge(p.id)} className="mt-1 text-xs font-medium text-[#0F6E56] dark:text-teal-400 hover:underline">
              Discharge now
            </button>
          )}
        </div>
      ) : (
        <p className="mt-2 text-sm text-slate-400">Empty</p>
      )}
    </div>
  );
}
