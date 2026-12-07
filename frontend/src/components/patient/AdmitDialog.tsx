import { useState } from 'react';
import { Dialog, DialogDescription, DialogHeader, DialogTitle } from '../ui/dialog';
import { Input } from '../ui/input';
import { Button } from '../ui/button';
import SeverityPicker from './SeverityPicker';
import { useSimulatorStore } from '../../hooks/useSimulatorStore';
import type { ESI } from '../../types';

const DEFAULT_MINS: Record<ESI, number> = { 1: 15, 2: 19, 3: 23, 4: 27, 5: 31 };

export default function AdmitDialog({ open, onOpenChange }: { open: boolean; onOpenChange: (o: boolean) => void }) {
  const { admit, busy } = useSimulatorStore();
  const [name, setName] = useState('');
  const [esi, setEsi] = useState<ESI>(3);
  const [mins, setMins] = useState('');

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const ok = await admit({ name: name.trim() || undefined, esi, est_mins: mins ? Number(mins) : undefined });
    if (ok) {
      setName('');
      setMins('');
      setEsi(3);
      onOpenChange(false);
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <form onSubmit={submit} className="space-y-5">
        <DialogHeader>
          <DialogTitle>Admit a patient</DialogTitle>
          <DialogDescription>They join the queue now. If a doctor and a bed are free, they're seen straight away.</DialogDescription>
        </DialogHeader>
        <label className="block space-y-1.5">
          <span className="text-xs font-medium text-slate-600 dark:text-slate-300">Name</span>
          <Input value={name} onChange={(e) => setName(e.target.value)} placeholder="Leave blank for an auto ID" autoFocus />
        </label>
        <div className="space-y-1.5">
          <span className="text-xs font-medium text-slate-600 dark:text-slate-300">Triage level</span>
          <SeverityPicker value={esi} onChange={setEsi} />
        </div>
        <label className="block space-y-1.5">
          <span className="text-xs font-medium text-slate-600 dark:text-slate-300">Expected treatment time (minutes)</span>
          <Input type="number" min={1} max={600} value={mins} onChange={(e) => setMins(e.target.value)} placeholder={`Default for ESI ${esi}: ${DEFAULT_MINS[esi]}`} />
        </label>
        <div className="flex justify-end gap-2">
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>Cancel</Button>
          <Button type="submit" disabled={busy}>Admit to queue</Button>
        </div>
      </form>
    </Dialog>
  );
}
