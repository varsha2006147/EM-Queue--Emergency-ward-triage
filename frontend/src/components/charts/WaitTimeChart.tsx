import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import type { ESI, EsiWait } from '../../types';
import { ESI_COLOR } from '../../lib/format';

/** Average minutes from arrival to doctor, per ESI level. */
export default function WaitTimeChart({ byEsi, height = 220 }: { byEsi: Record<string, EsiWait>; height?: number }) {
  const data = ([1, 2, 3, 4, 5] as ESI[]).map((e) => ({ esi: `ESI ${e}`, wait: byEsi[e]?.avg_wait ?? 0, seen: byEsi[e]?.seen ?? 0, e }));
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} margin={{ top: 8, right: 8, bottom: 0, left: -12 }}>
        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" strokeOpacity={0.1} />
        <XAxis dataKey="esi" tickLine={false} axisLine={false} fontSize={12} />
        <YAxis tickLine={false} axisLine={false} fontSize={12} unit=" m" allowDecimals={false} />
        <Tooltip formatter={(v, _n, item) => [`${v} min (${(item.payload as { seen: number }).seen} seen)`, 'Average wait']} cursor={{ fillOpacity: 0.05 }} />
        <Bar dataKey="wait" radius={[4, 4, 0, 0]}>
          {data.map((d) => <Cell key={d.e} fill={ESI_COLOR[d.e]} />)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
