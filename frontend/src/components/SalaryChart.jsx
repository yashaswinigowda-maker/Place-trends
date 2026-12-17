import React from 'react';
import { BarChart3 } from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, Tooltip } from 'recharts';
import GlassCard from './GlassCard';
import { SALARY_DISTRIBUTION } from '../data/mockData';

export default function SalaryChart() {
  return (
    <GlassCard className="p-4">
      <div className="mb-2 flex items-center gap-2">
        <BarChart3 className="h-4 w-4 text-cyan-400" />
        <h2 className="text-sm font-bold text-white">Salary Distribution</h2>
      </div>

      <div className="h-40 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={SALARY_DISTRIBUTION}>
            <defs>
              <linearGradient id="salGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#22D3EE" />
                <stop offset="100%" stopColor="#7C3AED" />
              </linearGradient>
            </defs>
            <XAxis dataKey="bucket" stroke="#94A3B8" fontSize={10} />
            <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }} />
            <Bar dataKey="count" fill="url(#salGrad)" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </GlassCard>
  );
}
