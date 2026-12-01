import type { Patient } from '../../types';
import ESIBadge from './ESIBadge';

interface PatientCardProps {
  patient: Patient;
}

export default function PatientCard({ patient }: PatientCardProps) {
  return (
    <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 transition-all hover:shadow-sm">
      <div className="flex items-center justify-between">
        <h3 className="font-semibold text-slate-900 dark:text-slate-100">{patient.name}</h3>
        <ESIBadge severity={patient.severity} />
      </div>
      <div className="mt-3 text-xs text-slate-500 space-y-1 tabular-nums">
        <p>ID: #{patient.id}</p>
        <p>Status: {patient.status}</p>
        <p>Treatment Remaining: {patient.treatment_remaining} mins</p>
      </div>
    </div>
  );
}
