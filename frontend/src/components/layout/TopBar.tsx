import { Moon, Pause, Play, Sun, UserPlus, Zap } from 'lucide-react';
import { useState } from 'react';
import { useSimulatorStore } from '../../hooks/useSimulatorStore';
import { wardClock } from '../../lib/format';
import AdmitDialog from '../patient/AdmitDialog';

const btn =
  'inline-flex items-center gap-1.5 h-8 px-3 rounded-lg text-xs font-medium transition border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800 disabled:opacity-50';

export default function TopBar() {
  const { ward, darkMode, toggleDarkMode, clockRunning, toggleClock, minutesPerSecond, tick, assignNext, busy } = useSimulatorStore();
  const [admitOpen, setAdmitOpen] = useState(false);
  const m = ward?.metrics;

  return (
    <header className="min-h-16 py-3 flex-wrap bg-white dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 px-4 sm:px-6 flex items-center justify-between gap-x-4 gap-y-2 shrink-0">
      <div className="flex items-center gap-2 sm:gap-4 min-w-0">
        <div className="flex items-baseline gap-2">
          <span className="hidden sm:inline text-xs text-slate-500 dark:text-slate-400">Ward time</span>
          <span className="font-mono text-lg font-semibold tabular-nums">{ward ? wardClock(ward.time) : '--:--'}</span>
        </div>
        <button onClick={toggleClock} className={`${btn} ${clockRunning ? '!border-[#0F6E56] !text-[#0F6E56] dark:!text-teal-400' : ''}`}
          title={clockRunning ? 'Pause the ward clock' : `Run the clock at ${minutesPerSecond} simulated min per second`}>
          {clockRunning ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
          {clockRunning ? `Running ×${minutesPerSecond}` : 'Run clock'}
        </button>
        <button onClick={() => tick(1)} className={btn} disabled={busy || clockRunning}>+1 min</button>
        <button onClick={() => tick(10)} className={`${btn} hidden sm:inline-flex`} disabled={busy || clockRunning}>+10 min</button>
        {m && (
          <span className="hidden xl:inline text-xs text-slate-500 dark:text-slate-400 tabular-nums">
            {m.waiting} waiting, {m.in_treatment} in treatment, {m.doctors_total - m.doctors_busy} doctor{m.doctors_total - m.doctors_busy === 1 ? '' : 's'} free
          </span>
        )}
      </div>

      <div className="flex items-center gap-2">
        <button onClick={() => assignNext()} className={btn} disabled={busy} title="Re-rank the queue and fill any free doctor and bed now">
          <Zap className="h-3.5 w-3.5" />
          <span className="hidden sm:inline">Assign now</span>
        </button>
        <button onClick={() => setAdmitOpen(true)}
          className="inline-flex items-center gap-1.5 h-8 px-3 rounded-lg text-xs font-semibold bg-[#0F6E56] hover:bg-[#0A5542] text-white transition">
          <UserPlus className="h-3.5 w-3.5" />
          <span>Admit<span className="hidden sm:inline"> patient</span></span>
        </button>
        <button onClick={toggleDarkMode} className={`${btn} px-2`} aria-label={darkMode ? 'Light mode' : 'Dark mode'}>
          {darkMode ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
        </button>
      </div>
      <AdmitDialog open={admitOpen} onOpenChange={setAdmitOpen} />
    </header>
  );
}
