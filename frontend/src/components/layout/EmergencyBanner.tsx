import { AlertTriangle } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useSimulatorStore } from '../../hooks/useSimulatorStore';
import { minutes } from '../../lib/format';

/** Shown only while an ESI 1 (resuscitation) patient is waiting for a doctor and bed. */
export default function EmergencyBanner() {
  const ward = useSimulatorStore((s) => s.ward);
  const critical = ward?.queue.filter((q) => q.esi === 1) ?? [];
  if (!critical.length) return null;
  const longest = Math.max(...critical.map((c) => c.waited));
  const noBed = ward!.metrics.beds_occupied === ward!.metrics.beds_total;
  const noDoc = ward!.metrics.doctors_busy === ward!.metrics.doctors_total;

  return (
    <div role="alert" className="bg-red-600 text-white px-4 sm:px-6 py-2 flex items-center justify-between gap-4">
      <div className="flex items-center gap-3 text-sm">
        <span className="relative flex h-2.5 w-2.5">
          <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-white opacity-75" />
          <span className="relative inline-flex h-2.5 w-2.5 rounded-full bg-white" />
        </span>
        <AlertTriangle className="h-4 w-4 shrink-0" />
        <span>
          <strong>{critical.length} resuscitation patient{critical.length === 1 ? '' : 's'}</strong> waiting, longest {minutes(longest)}.
          {(noBed || noDoc) && ` No free ${noDoc && noBed ? 'doctor or bed' : noDoc ? 'doctor' : 'bed'}.`}
        </span>
      </div>
      <Link to="/resources" className="text-xs font-semibold bg-white text-red-700 hover:bg-red-50 px-3 py-1.5 rounded-md">
        {noDoc && !noBed ? 'Free up a doctor' : noBed && !noDoc ? 'Free up a bed' : 'Open resources'}
      </Link>
    </div>
  );
}
