import { Sun, Moon, Play, RefreshCw, UserPlus, Zap, Clock } from 'lucide-react';
import { useSimulatorStore } from '../../hooks/useSimulatorStore';

export default function TopBar() {
  const {
    darkMode,
    toggleDarkMode,
    autoPolling,
    toggleAutoPolling,
    tick,
    assignNext,
    seed,
    reset,
    isLoading,
  } = useSimulatorStore();

  return (
    <header className="h-16 bg-white dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 px-6 flex items-center justify-between shrink-0">
      <div className="flex items-center space-x-3">
        <span className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
          Simulation Controls
        </span>
      </div>

      <div className="flex items-center space-x-3">
        {/* Quick Simulation Action Buttons */}
        <button
          onClick={() => assignNext()}
          className="inline-flex items-center space-x-1.5 px-3 py-1.5 bg-[#0F6E56] hover:bg-[#0A5542] text-white text-xs font-medium rounded-lg transition shadow-sm"
          title="Assign next queue patient to free doctor & bed"
        >
          <Zap className="h-3.5 w-3.5" />
          <span>Assign Next</span>
        </button>

        <button
          onClick={() => tick(1)}
          className="inline-flex items-center space-x-1 py-1.5 px-2.5 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 text-xs font-medium rounded-lg transition border border-slate-200 dark:border-slate-700"
          title="Advance simulation by 1 minute"
        >
          <Clock className="h-3.5 w-3.5" />
          <span>+1m</span>
        </button>

        <button
          onClick={() => tick(5)}
          className="inline-flex items-center space-x-1 py-1.5 px-2.5 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 text-xs font-medium rounded-lg transition border border-slate-200 dark:border-slate-700"
          title="Advance simulation by 5 minutes"
        >
          <Clock className="h-3.5 w-3.5" />
          <span>+5m</span>
        </button>

        <button
          onClick={() => seed(5)}
          className="inline-flex items-center space-x-1 py-1.5 px-2.5 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 text-xs font-medium rounded-lg transition border border-slate-200 dark:border-slate-700"
          title="Seed 5 demo patients"
        >
          <UserPlus className="h-3.5 w-3.5" />
          <span>Seed 5</span>
        </button>

        <button
          onClick={() => reset()}
          className="inline-flex items-center space-x-1 py-1.5 px-2.5 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 text-xs font-medium rounded-lg transition border border-slate-200 dark:border-slate-700"
          title="Reset simulation to default state"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${isLoading ? 'animate-spin' : ''}`} />
          <span>Reset</span>
        </button>

        <div className="h-4 w-px bg-slate-200 dark:bg-slate-800 mx-1" />

        {/* Live Auto-Polling Toggle */}
        <button
          onClick={toggleAutoPolling}
          className={`inline-flex items-center space-x-1.5 px-2.5 py-1.5 rounded-lg text-xs font-medium transition border ${
            autoPolling
              ? 'bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-400 dark:border-emerald-800'
              : 'bg-slate-100 text-slate-600 border-slate-200 dark:bg-slate-800 dark:text-slate-400 dark:border-slate-700'
          }`}
        >
          <Play className={`h-3 w-3 ${autoPolling ? 'fill-current' : ''}`} />
          <span>{autoPolling ? 'Live' : 'Paused'}</span>
        </button>

        {/* Dark Mode Toggle */}
        <button
          onClick={toggleDarkMode}
          className="p-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700 transition border border-slate-200 dark:border-slate-700"
          title="Toggle dark mode"
        >
          {darkMode ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
        </button>
      </div>
    </header>
  );
}
