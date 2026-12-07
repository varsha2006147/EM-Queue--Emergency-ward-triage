import { useEffect } from 'react';
import { Outlet } from 'react-router-dom';
import { X } from 'lucide-react';
import Sidebar, { MobileNav } from './Sidebar';
import TopBar from './TopBar';
import EmergencyBanner from './EmergencyBanner';
import { useSimulatorStore } from '../../hooks/useSimulatorStore';
import { usePolling } from '../../hooks/usePolling';

export default function Layout() {
  const { refresh, live, clockRunning, minutesPerSecond, tick, error, clearError } = useSimulatorStore();

  useEffect(() => {
    refresh();
  }, [refresh]);

  // Live view: pick up changes made elsewhere (another tab, the API docs, the old dashboard).
  usePolling(refresh, 2000, live && !clockRunning);
  // Running clock: advance simulated time every real second.
  usePolling(() => tick(minutesPerSecond), 1000, clockRunning);

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <MobileNav />
        <EmergencyBanner />
        <TopBar />
        {error && (
          <div role="alert" className="mx-4 sm:mx-6 mt-4 flex items-start justify-between gap-3 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300">
            <span>{error}</span>
            <button onClick={clearError} aria-label="Dismiss" className="opacity-70 hover:opacity-100">
              <X className="h-4 w-4" />
            </button>
          </div>
        )}
        <main id="main" className="flex-1 overflow-y-auto">
          <div className="mx-auto max-w-[1400px] px-4 py-5 sm:px-6 sm:py-6">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}
