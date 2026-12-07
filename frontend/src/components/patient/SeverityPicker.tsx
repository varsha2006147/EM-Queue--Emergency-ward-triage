import type { ESI } from '../../types';
import { ESI_LABEL } from '../../lib/format';
import ESIBadge from './ESIBadge';

export default function SeverityPicker({ value, onChange }: { value: ESI; onChange: (esi: ESI) => void }) {
  const levels: ESI[] = [1, 2, 3, 4, 5];
  return (
    <div className="grid grid-cols-5 gap-2" role="radiogroup" aria-label="ESI level">
      {levels.map((level) => (
        <button key={level} type="button" role="radio" aria-checked={value === level} onClick={() => onChange(level)}
          className={`flex flex-col items-center gap-1.5 rounded-lg border p-2 text-[11px] transition ${
            value === level ? 'border-[#0F6E56] ring-2 ring-[#0F6E56]/30' : 'border-slate-200 dark:border-slate-800 hover:border-slate-300'
          }`}>
          <ESIBadge esi={level} />
          <span className="text-slate-600 dark:text-slate-400 leading-tight text-center">{ESI_LABEL[level]}</span>
        </button>
      ))}
    </div>
  );
}
