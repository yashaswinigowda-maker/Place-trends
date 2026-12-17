import React, { useState } from 'react';
import { Trophy } from 'lucide-react';
import GlassCard from './GlassCard';
import { TOP_COMPANIES } from '../data/mockData';

export default function TopCompanies() {
  const [filter, setFilter] = useState('This Year');

  return (
    <GlassCard className="p-4">
      <div className="mb-3 flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Trophy className="h-4 w-4 text-amber-400" />
          <h2 className="text-sm font-bold text-white">Top Recruiting Companies</h2>
        </div>

        <select
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="rounded-full border border-white/15 bg-white/5 px-3 py-1 text-[11px] text-slate-200 focus:outline-none"
        >
          <option value="This Year" className="bg-[#0B1030]">This Year</option>
          <option value="All 4 Years" className="bg-[#0B1030]">All 4 Years</option>
        </select>
      </div>

      <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-5">
        {TOP_COMPANIES.map((co) => (
          <div
            key={co.name}
            className="flex flex-col items-center justify-center rounded-xl border border-white/10 bg-white/5 p-3 text-center transition hover:border-purple-400/50"
          >
            <div className={`mb-2 flex h-9 w-9 items-center justify-center rounded-lg bg-gradient-to-br ${co.color} text-sm font-extrabold text-white shadow`}>
              {co.short}
            </div>
            <div className="text-xs font-semibold text-white">{co.name}</div>
            <div className="text-[11px] text-slate-400">{co.offers} Offers</div>
          </div>
        ))}
      </div>
    </GlassCard>
  );
}
