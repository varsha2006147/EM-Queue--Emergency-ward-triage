interface ESIBadgeProps {
  severity: 1 | 2 | 3 | 4 | 5;
  showLabel?: boolean;
}

const esiConfig = {
  1: {
    label: 'Resuscitation',
    bgColor: 'bg-red-600',
    textColor: 'text-white',
    ringColor: 'ring-red-600/30',
  },
  2: {
    label: 'Emergency',
    bgColor: 'bg-orange-500',
    textColor: 'text-white',
    ringColor: 'ring-orange-500/30',
  },
  3: {
    label: 'Urgent',
    bgColor: 'bg-amber-400',
    textColor: 'text-slate-950',
    ringColor: 'ring-amber-400/30',
  },
  4: {
    label: 'Less Urgent',
    bgColor: 'bg-green-500',
    textColor: 'text-white',
    ringColor: 'ring-green-500/30',
  },
  5: {
    label: 'Non-Urgent',
    bgColor: 'bg-blue-500',
    textColor: 'text-white',
    ringColor: 'ring-blue-500/30',
  },
};

export default function ESIBadge({ severity, showLabel = true }: ESIBadgeProps) {
  const config = esiConfig[severity] || esiConfig[3];

  return (
    <span
      className={`inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-md text-xs font-semibold ring-1 ring-inset ${config.ringColor} ${config.bgColor} ${config.textColor}`}
    >
      <span className="font-mono font-bold">ESI {severity}</span>
      {showLabel && <span className="opacity-90">• {config.label}</span>}
    </span>
  );
}
