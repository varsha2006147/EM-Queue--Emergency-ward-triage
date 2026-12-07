import { NavLink } from 'react-router-dom';
import { useSimulatorStore } from '../../hooks/useSimulatorStore';
import {
  LayoutDashboard,
  ListOrdered,
  Users,
  Building2,
  BarChart3,
  Compass,
  Settings,
  Activity,
} from 'lucide-react';

export const navItems = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/queue', label: 'Queue', icon: ListOrdered },
  { path: '/patients', label: 'Patients', icon: Users },
  { path: '/resources', label: 'Resources', icon: Building2 },
  { path: '/reports', label: 'Reports', icon: BarChart3 },
  { path: '/onboarding', label: 'How triage works', icon: Compass },
  { path: '/settings', label: 'Settings', icon: Settings },
];

export default function Sidebar() {
  return (
    <aside className="hidden lg:flex w-60 bg-slate-950 text-slate-300 flex-col min-h-screen border-r border-slate-800 shrink-0">
      {/* Brand Header */}
      <div className="p-5 flex items-center space-x-3 border-b border-slate-800">
        <div className="h-9 w-9 rounded-xl bg-[#0F6E56] flex items-center justify-center text-white shadow-sm">
          <Activity className="h-5 w-5" />
        </div>
        <div>
          <h1 className="font-bold text-white text-base leading-tight tracking-tight">EM-Queue</h1>
          <p className="text-xs text-slate-400 font-medium">Emergency Ward Triage</p>
        </div>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === '/'}
              className={({ isActive }) =>
                `flex items-center space-x-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-[#0F6E56] text-white shadow-sm'
                    : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/60'
                }`
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* System Status Footer */}
      <SidebarStatus />
    </aside>
  );
}

function SidebarStatus() {
  const { ward, error } = useSimulatorStore();
  const ok = Boolean(ward) && !error;
  return (
    <div className="p-4 border-t border-slate-800/80 text-xs text-slate-500 space-y-1">
      <div className="flex items-center gap-2">
        <span className={`h-2 w-2 rounded-full ${ok ? 'bg-emerald-400' : 'bg-red-500'}`} />
        <span className={ok ? 'text-slate-300' : 'text-red-400'}>{ok ? 'API connected' : 'API not reachable'}</span>
      </div>
      {ward && (
        <div>
          {ward.policy === 'priority' ? 'Priority triage' : 'First come, first served'}, {ward.storage === 'mysql' ? 'saved to MySQL' : 'in memory'}
        </div>
      )}
    </div>
  );
}

/** Below the large breakpoint the sidebar collapses into this scrollable strip. */
export function MobileNav() {
  return (
    <nav aria-label="Sections" className="lg:hidden flex gap-1 overflow-x-auto px-3 py-2 bg-slate-950 shrink-0">
      {navItems.map((item) => (
        <NavLink key={item.path} to={item.path} end={item.path === '/'}
          className={({ isActive }) => `whitespace-nowrap px-3 py-1.5 rounded-md text-xs font-medium ${isActive ? 'bg-[#0F6E56] text-white' : 'text-slate-400'}`}>
          {item.label}
        </NavLink>
      ))}
    </nav>
  );
}
