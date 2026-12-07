import { motion, useReducedMotion } from 'framer-motion';

/**
 * A heartbeat line that speeds up and turns red while resuscitation (ESI 1)
 * patients are waiting. Calm teal and slow when nobody critical is waiting.
 */
export default function HeartbeatPulse({ critical }: { critical: number }) {
  const reduce = useReducedMotion();
  const alarm = critical > 0;
  const duration = alarm ? Math.max(0.5, 1.4 - critical * 0.25) : 2.4;
  const color = alarm ? '#dc2626' : '#0F6E56';
  const path = 'M0 30 H70 L80 30 L88 12 L96 48 L104 4 L112 40 L118 30 H200 L210 30 L218 12 L226 48 L234 4 L242 40 L248 30 H320';

  return (
    <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 flex items-center gap-4">
      <svg viewBox="0 0 320 52" className="h-12 flex-1" role="img" aria-label={alarm ? `${critical} critical patients waiting` : 'No critical patients waiting'}>
        <path d={path} fill="none" stroke={color} strokeOpacity="0.15" strokeWidth="2" />
        <motion.path
          key={alarm ? 'alarm' : 'calm'}
          d={path}
          fill="none"
          stroke={color}
          strokeWidth="2.5"
          strokeLinecap="round"
          strokeLinejoin="round"
          initial={{ pathLength: 0, pathOffset: 0 }}
          animate={reduce ? { pathLength: 1 } : { pathLength: [0, 0.35, 0.35], pathOffset: [0, 0.65, 1] }}
          transition={reduce ? undefined : { duration, repeat: Infinity, ease: 'linear' }}
        />
      </svg>
      <div className="text-right shrink-0">
        <p className={`text-sm font-semibold ${alarm ? 'text-red-600 dark:text-red-400' : ''}`}>
          {alarm ? `${critical} critical waiting` : 'No critical patients waiting'}
        </p>
        <p className="text-xs text-slate-500 dark:text-slate-400">ESI 1 resuscitation</p>
      </div>
    </div>
  );
}
