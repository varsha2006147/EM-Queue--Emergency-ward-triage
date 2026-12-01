import ESIBadge from './ESIBadge';

interface SeverityPickerProps {
  value: 1 | 2 | 3 | 4 | 5;
  onChange: (severity: 1 | 2 | 3 | 4 | 5) => void;
}

export default function SeverityPicker({ value, onChange }: SeverityPickerProps) {
  const levels: (1 | 2 | 3 | 4 | 5)[] = [1, 2, 3, 4, 5];

  return (
    <div className="flex flex-wrap gap-2">
      {levels.map((level) => (
        <button
          key={level}
          type="button"
          onClick={() => onChange(level)}
          className={`rounded-lg transition border ${
            value === level
              ? 'ring-2 ring-[#0F6E56] border-transparent'
              : 'opacity-70 hover:opacity-100 border-slate-200 dark:border-slate-800'
          }`}
        >
          <ESIBadge severity={level} />
        </button>
      ))}
    </div>
  );
}
