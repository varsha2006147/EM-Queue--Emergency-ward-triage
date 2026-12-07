import { Link } from 'react-router-dom';
import { useSimulatorStore } from '../hooks/useSimulatorStore';
import KPIStrip from '../components/dashboard/KPIStrip';
import HeartbeatPulse from '../components/dashboard/HeartbeatPulse';
import TrackBoardTable from '../components/dashboard/TrackBoardTable';
import EventTicker from '../components/dashboard/EventTicker';
import FloorPlan from '../components/resources/FloorPlan';
import WaitTimeChart from '../components/charts/WaitTimeChart';
import UtilizationChart from '../components/charts/UtilizationChart';
import Panel, { Loading } from '../components/common/Panel';

export default function Dashboard() {
  const ward = useSimulatorStore((s) => s.ward);
  if (!ward) return <Loading />;
  const m = ward.metrics;
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight">Ward overview</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            {ward.policy === 'priority' ? 'Ranked by triage level and time waited.' : 'First come, first served (comparison mode).'}
          </p>
        </div>
        <div className="w-full md:w-[440px]"><HeartbeatPulse critical={m.critical_waiting} /></div>
      </div>

      <KPIStrip m={m} />

      <div className="grid gap-5 xl:grid-cols-5">
        <Panel title="Next to be seen" flush className="xl:col-span-3"
          action={<Link to="/queue" className="text-xs font-medium text-[#0F6E56] dark:text-teal-400 hover:underline">Open queue</Link>}>
          <TrackBoardTable queue={ward.queue} limit={8} />
        </Panel>
        <Panel title="Beds" className="xl:col-span-2"
          action={<Link to="/resources" className="text-xs font-medium text-[#0F6E56] dark:text-teal-400 hover:underline">Manage</Link>}>
          <FloorPlan beds={ward.beds} compact />
        </Panel>
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <Panel title="Waiting vs in treatment">
          {ward.timeline.length > 1 ? <UtilizationChart data={ward.timeline} /> : <p className="py-16 text-center text-sm text-slate-500">Run the clock to draw the ward over time.</p>}
        </Panel>
        <Panel title="Average wait by triage level">
          <WaitTimeChart byEsi={ward.wait_by_esi} />
        </Panel>
      </div>

      <Panel title="Ward log" flush>
        <EventTicker events={ward.events} limit={10} />
      </Panel>
    </div>
  );
}
