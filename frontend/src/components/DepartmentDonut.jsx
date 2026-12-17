import React from 'react';
import { GraduationCap } from 'lucide-react';
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip } from 'recharts';
import GlassCard from './GlassCard';
import { DEPARTMENT_DATA } from '../data/mockData';

export default function DepartmentDonut() {
  return (
    <GlassCard className="p-4">
      <div className="mb-2 flex items-center gap-2">
        <GraduationCap className="h-4 w-4 text-purple-400" />
        <h2 className="text-sm font-bold text-white">Department-wise Placement</h2>
      </div>

      <div className="grid grid-cols-2 items-center gap-2">
        <div className="h-40 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie data={DEPARTMENT_DATA} dataKey="value" nameKey="name" innerRadius={38} outerRadius={58} paddingAngle={3}>
                {DEPARTMENT_DATA.map((entry) => (
                  <Cell key={entry.name} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }} />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="space-y-2">
          {DEPARTMENT_DATA.map((d) => (
            <div key={d.name} className="flex items-center justify-between text-xs">
              <div className="flex items-center gap-2 text-slate-300">
                <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: d.color }} />
                <span>{d.name}</span>
              </div>
              <span className="font-semibold text-white">{d.value}%</span>
            </div>
          ))}
        </div>
      </div>
    </GlassCard>
  );
}
