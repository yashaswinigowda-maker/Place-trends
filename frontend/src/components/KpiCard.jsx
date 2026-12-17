import React, { useEffect, useState } from 'react';
import { Users, Briefcase, IndianRupee, Star, TrendingUp } from 'lucide-react';
import { ResponsiveContainer, LineChart, Line } from 'recharts';
import GlassCard from './GlassCard';

const ICONS = {
  users: Users,
  briefcase: Briefcase,
  'indian-rupee': IndianRupee,
  star: Star,
};

export default function KpiCard({ metric }) {
  const [displayVal, setDisplayVal] = useState(0);
  const Icon = ICONS[metric.icon] || Star;

  useEffect(() => {
    let frame = 0;
    const total = 24;
    const timer = setInterval(() => {
      frame += 1;
      const ratio = Math.min(1, frame / total);
      setDisplayVal(metric.value * ratio);
      if (frame >= total) clearInterval(timer);
    }, 18);
    return () => clearInterval(timer);
  }, [metric.value]);

  const formatted = metric.decimals
    ? displayVal.toFixed(metric.decimals)
    : Math.round(displayVal).toLocaleString();

  const sparkData = metric.sparkline.map((v, idx) => ({ idx, v }));

  return (
    <GlassCard className="p-4">
      <div className="flex items-start justify-between gap-2">
        <div className={`flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br ${metric.accent} text-white shadow-md`}>
          <Icon className="h-4 w-4" />
        </div>
        <div className="h-9 w-20">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={sparkData}>
              <Line type="monotone" dataKey="v" stroke={metric.stroke} strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="mt-3">
        <div className="text-[11px] font-medium text-slate-300">{metric.label}</div>
        <div className="mt-0.5 text-2xl font-extrabold text-white">
          {formatted}
          {metric.suffix}
        </div>
        <div className="mt-1 inline-flex items-center gap-1 text-[11px] font-semibold text-green-400">
          <TrendingUp className="h-3 w-3" />
          <span>{metric.delta}</span>
        </div>
      </div>
    </GlassCard>
  );
}
