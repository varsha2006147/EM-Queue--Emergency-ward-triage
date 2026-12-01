import { useEffect } from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';
import TopBar from './TopBar';
import EmergencyBanner from './EmergencyBanner';
import { useSimulatorStore } from '../../hooks/useSimulatorStore';
import { usePolling } from '../../hooks/usePolling';

export default function Layout() {
  const { fetchData, autoPolling, pollingInterval } = useSimulatorStore();

  // Initial fetch
  useEffect(() => {
    fetchData();
  }, [fetchData]);

  // Periodic auto polling
  usePolling(fetchData, pollingInterval, autoPolling);

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden bg-gradient-to-br from-slate-50 to-white dark:from-slate-950 dark:to-slate-900">
        <EmergencyBanner />
        <TopBar />
        <main className="flex-1 overflow-y-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
