import { BedDouble, Stethoscope } from 'lucide-react';
import { useSimulatorStore } from '../hooks/useSimulatorStore';
import FloorPlan from '../components/resources/FloorPlan';
import DoctorRosterItem from '../components/resources/DoctorRosterItem';
import { Button } from '../components/ui/button';
import Panel, { Loading, PageHeader } from '../components/common/Panel';

export default function Resources() {
  const s = useSimulatorStore();
  const ward = s.ward;
  if (!ward) return <Loading />;
  const freeBed = [...ward.beds].reverse().find((b) => !b.occupied);
  const m = ward.metrics;
  return (
    <div className="space-y-5">
      <PageHeader title="Doctors and beds"
        sub="A patient is seen only when a doctor and a bed are both free. Adding either one assigns the next patient straight away. You can only remove a doctor or bed that is free.">
      </PageHeader>
      <div className="grid gap-5 xl:grid-cols-3">
        <Panel title={`Beds, ${m.beds_occupied} of ${m.beds_total} occupied`} className="xl:col-span-2"
          action={
            <div className="flex gap-2">
              <Button size="sm" variant="outline" disabled={!freeBed} onClick={() => freeBed && s.removeBed(freeBed.id)}>Remove a free bed</Button>
              <Button size="sm" onClick={() => s.addBed()}><BedDouble className="h-3.5 w-3.5 mr-1.5" />Add bed</Button>
            </div>
          }>
          <FloorPlan beds={ward.beds} onDischarge={s.discharge} />
        </Panel>
        <Panel title={`Doctors, ${m.doctors_busy} of ${m.doctors_total} busy`} flush
          action={<Button size="sm" onClick={() => s.addDoctor()}><Stethoscope className="h-3.5 w-3.5 mr-1.5" />Add doctor</Button>}>
          <ul className="divide-y divide-slate-100 dark:divide-slate-800">
            {ward.doctors.map((d) => <DoctorRosterItem key={d.id} doctor={d} onRemove={s.removeDoctor} />)}
          </ul>
        </Panel>
      </div>
    </div>
  );
}
