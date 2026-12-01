import { AlertTriangle, PlusCircle } from 'lucide-react';
import { useSimulatorStore } from '../../hooks/useSimulatorStore';

export default function EmergencyBanner() {
  const { patients, quickAdmitLevel1 } = useSimulatorStore();

  const level1Patients = patients.filter((p) => p.severity === 1 && p.status === 'QUEUED');

  if (level1Patients.length === 0) return null;

  return (
    <div className="bg-gradient-to-r from-red-600 via-red-700 to-red-600 text-white px-4 py-2.5 shadow-md flex items-center justify-between animate-pulse">
      <div className="flex items-center space-x-3">
        <AlertTriangle className="h-5 w-5 text-yellow-300 shrink-0" />
        <span className="text-sm font-semibold tracking-wide">
          CRITICAL ALERT: {level1Patients.length} Level 1 Resuscitation patient(s) waiting in queue!
        </span>
      </div>
      <button
        onClick={() => quickAdmitLevel1()}
        className="text-xs bg-white text-red-700 hover:bg-red-50 font-bold px-3 py-1.5 rounded-lg transition flex items-center space-x-1.5 shadow-sm"
      >
        <PlusCircle className="h-3.5 w-3.5" />
        <span>Quick Admit L1</span>
      </button>
    </div>
  );
}
