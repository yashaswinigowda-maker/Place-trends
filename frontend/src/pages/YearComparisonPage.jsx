import React, { useState } from 'react';
import { ArrowDownRight, ArrowUpRight } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import ChartCard from '../components/ChartCard';
import { ACADEMIC_YEARS } from '../data/demoPlacements';
import { usePlacements } from '../context/PlacementContext';
import { computeKpis } from '../services/placementService';

export default function YearComparisonPage() {
  const { allRecords, department } = usePlacements();
  const [yearA, setYearA] = useState('2023');
  const [yearB, setYearB] = useState('2025');

  const scope = department === 'ALL' ? allRecords : allRecords.filter((r) => r.department === department);
  const kpiA = computeKpis(scope.filter((r) => r.academicYear === yearA));
  const kpiB = computeKpis(scope.filter((r) => r.academicYear === yearB));

  const metrics = [
    { label: 'Placement %', a: kpiA.placementPct, b: kpiB.placementPct, unit: '%' },
    { label: 'Students Placed', a: kpiA.studentsPlaced, b: kpiB.studentsPlaced, unit: '' },
    { label: 'Average Package', a: kpiA.avgPackage, b: kpiB.avgPackage, unit: ' LPA' },
    { label: 'Highest Package', a: kpiA.highestPackage, b: kpiB.highestPackage, unit: ' LPA' },
    { label: 'Recruiting Companies', a: kpiA.totalCompanies, b: kpiB.totalCompanies, unit: '' },
  ];

  const chartData = metrics.map((m) => ({
    metric: m.label,
    [yearA]: m.a,
    [yearB]: m.b,
  }));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-4 rounded-xl border border-slate-200/80 bg-white p-4 shadow-sm">
        <div>
          <label className="block text-xs font-semibold text-slate-500">Baseline Year</label>
          <select value={yearA} onChange={(e) => setYearA(e.target.value)} className="mt-1 rounded-lg border border-slate-200 px-3 py-1.5 text-sm font-medium text-slate-800">
            {ACADEMIC_YEARS.map((y) => (
              <option key={y} value={y}>{y}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-500">Comparison Year</label>
          <select value={yearB} onChange={(e) => setYearB(e.target.value)} className="mt-1 rounded-lg border border-slate-200 px-3 py-1.5 text-sm font-medium text-slate-800">
            {ACADEMIC_YEARS.map((y) => (
              <option key={y} value={y}>{y}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {metrics.map((m) => {
          const diff = Number((m.b - m.a).toFixed(2));
          const up = diff >= 0;
          return (
            <div key={m.label} className="rounded-xl border border-slate-200/80 bg-white p-4 shadow-sm text-slate-900">
              <p className="text-xs font-semibold uppercase text-slate-500">{m.label}</p>
              <div className="mt-2 flex items-baseline justify-between">
                <span className="text-xl font-bold">{m.b}{m.unit}</span>
                <span className={`inline-flex items-center text-xs font-semibold ${up ? 'text-emerald-600' : 'text-rose-600'}`}>
                  {up ? <ArrowUpRight className="h-3.5 w-3.5" /> : <ArrowDownRight className="h-3.5 w-3.5" />}
                  {up ? `+${diff}` : diff}{m.unit}
                </span>
              </div>
              <p className="mt-1 text-xs text-slate-400">vs {m.a}{m.unit} in {yearA}</p>
            </div>
          );
        })}
      </div>

      <ChartCard title={`Side-by-Side Comparison: ${yearA} vs ${yearB}`} subtitle="Key placement indicators">
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis dataKey="metric" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey={yearA} fill="#94A3B8" radius={[4, 4, 0, 0]} />
              <Bar dataKey={yearB} fill="#2563EB" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </ChartCard>
    </div>
  );
}
