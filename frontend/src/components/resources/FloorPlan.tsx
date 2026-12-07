import type { Bed } from '../../types';
import BedTile from './BedTile';

export default function FloorPlan({ beds, onDischarge, compact }: { beds: Bed[]; onDischarge?: (id: number) => void; compact?: boolean }) {
  return (
    <div className={`grid gap-3 ${compact ? 'grid-cols-2 sm:grid-cols-3' : 'grid-cols-2 md:grid-cols-3 xl:grid-cols-4'}`}>
      {beds.map((b) => <BedTile key={b.id} bed={b} onDischarge={onDischarge} compact={compact} />)}
    </div>
  );
}
