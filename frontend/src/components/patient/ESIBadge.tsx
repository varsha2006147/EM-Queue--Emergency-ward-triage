import type { ESI } from '../../types';
import { ESI_LABEL } from '../../lib/format';

const style: Record<ESI, string> = {
  1: 'bg-red-600 text-white',
  2: 'bg-orange-500 text-white',
  3: 'bg-amber-400 text-slate-950',
  4: 'bg-green-500 text-white',
  5: 'bg-blue-500 text-white',
};

/** ESI colours are reserved for patient acuity and appear nowhere else in the UI. */
export default function ESIBadge({ esi, showLabel = false }: { esi: ESI; showLabel?: boolean }) {
  return (
    <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-md text-xs font-semibold tabular-nums ${style[esi] ?? style[3]}`}
      title={`ESI ${esi}: ${ESI_LABEL[esi]}`}>
      ESI {esi}
      {showLabel && <span className="font-medium opacity-90">{ESI_LABEL[esi]}</span>}
    </span>
  );
}
