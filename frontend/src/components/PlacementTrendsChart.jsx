import React, { useState } from 'react';
import { BarChart2 } from 'lucide-react';
import {
  ResponsiveContainer, ComposedChart, Bar, Line, XAxis, YAxis, Tooltip, CartesianGrid, Legend,
} from 'recharts';
import GlassCard from './GlassCard';
import { PLACEMENT_TRENDS } from '../data/mockData';

export default function PlacementTrendsChart() {
  const [range, setRange] = useState(4);
  const data = PLACEMENT_TRENDS.slice(-range);

  return (
    <GlassCard className="p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <BarChart2 className="h-5 w-5 text-cyan-400" />
          <div>
            <h2 className="text-sm font-bold text-white">Placement Trends</h2>
            <p className="text-[11px] text-slate-400">Year-wise placement statistics</p>
          </div>
        </div>

        <div className="flex items-center rounded-full border border-white/10 bg-white/5 p-0.5 text-[11px]">
          {[4, 3, 2].map((n) => (
            <button
              key={n}
              type="button"
              onClick={() => setRange(n)}
              className={`rounded-full px-3 py-1 font-medium transition ${
                range === n ? 'bg-gradient-to-r from-purple-600 to-blue-500 text-white' : 'text-slate-300 hover:text-white'
              }`}
            >
              {n} Years
            </button>
          ))}
        </div>
      </div>

      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={data}>
            <defs>
              <linearGradient id="barGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#A855F7" />
                <stop offset="100%" stopColor="#3B82F6" />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="rgba(255,255,255,0.08)" vertical={false} />
            <XAxis dataKey="year" stroke="#94A3B8" fontSize={11} />
            <YAxis domain={[0, 100]} stroke="#94A3B8" fontSize={11} unit="%" />
            <Tooltip
              contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '10px', fontSize: '12px' }}
            />
            <Legend wrapperStyle={{ fontSize: '11px' }} />
            <Bar dataKey="placementPct" name="Placement Percentage" fill="url(#barGrad)" radius={[8, 8, 0, 0]} barSize={38} />
            <Line type="monotone" dataKey="companies" name="Companies Visited" stroke="#22D3EE" strokeWidth={2.5} dot={{ r: 4, fill: '#22D3EE' }} />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    </GlassCard>
  );
}
