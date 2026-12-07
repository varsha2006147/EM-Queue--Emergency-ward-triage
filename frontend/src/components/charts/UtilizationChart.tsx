import { Area, AreaChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { wardClock } from '../../lib/format';

/** Waiting-room size and patients in treatment over ward time, rebuilt from the event log. */
export default function UtilizationChart({ data, height = 220 }: { data: { t: number; waiting: number; in_treatment: number }[]; height?: number }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data} margin={{ top: 8, right: 8, bottom: 0, left: -20 }}>
        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" strokeOpacity={0.1} />
        <XAxis dataKey="t" tickFormatter={wardClock} tickLine={false} axisLine={false} fontSize={12} minTickGap={24} />
        <YAxis tickLine={false} axisLine={false} fontSize={12} allowDecimals={false} />
        <Tooltip labelFormatter={(t) => `Ward time ${wardClock(Number(t))}`} />
        <Legend iconType="circle" wrapperStyle={{ fontSize: 12 }} />
        <Area type="stepAfter" dataKey="in_treatment" name="In treatment" stroke="#0F6E56" fill="#0F6E56" fillOpacity={0.15} strokeWidth={2} />
        <Area type="stepAfter" dataKey="waiting" name="Waiting" stroke="#64748b" fill="#64748b" fillOpacity={0.1} strokeWidth={2} />
      </AreaChart>
    </ResponsiveContainer>
  );
}
