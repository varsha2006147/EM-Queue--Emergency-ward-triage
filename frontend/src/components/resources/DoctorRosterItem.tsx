import { Stethoscope } from 'lucide-react';
import type { Doctor } from '../../types';
import { minutes } from '../../lib/format';
import ESIBadge from '../patient/ESIBadge';

export default function DoctorRosterItem({ doctor, onRemove }: { doctor: Doctor; onRemove?: (id: number) => void }) {
  const p = doctor.patient;
  return (
    <li className="flex items-center gap-3 px-4 py-3">
      <span className={`h-9 w-9 shrink-0 rounded-full grid place-items-center ${p ? 'bg-slate-900 text-white dark:bg-slate-100 dark:text-slate-900' : 'bg-teal-50 text-[#0F6E56] dark:bg-teal-950 dark:text-teal-400'}`}>
        <Stethoscope className="h-4 w-4" />
      </span>
      <div className="min-w-0 flex-1">
        <p className="text-sm font-medium truncate">{doctor.name.replace('_', ' ')}</p>
        <p className="text-xs text-slate-500 dark:text-slate-400 truncate">
          {p ? <>Treating {p.name}, about {minutes(p.remaining)} left</> : 'Available'}
        </p>
      </div>
      {p ? <ESIBadge esi={p.esi} /> : onRemove && (
        <button onClick={() => onRemove(doctor.id)} className="text-xs text-slate-500 hover:text-red-600">Remove</button>
      )}
    </li>
  );
}
