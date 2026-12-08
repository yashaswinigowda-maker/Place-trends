import React, { useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import ChartCard from '../components/ChartCard';
import DataTable from '../components/DataTable';
import { usePlacements } from '../context/PlacementContext';
import { getDepartmentSummary, getYearlySummary } from '../services/placementService';

const COLORS = ['#0F172A', '#2563EB', '#0D9488', '#4F46E5', '#06B6D4', '#F59E0B'];

export default function DepartmentAnalyticsPage() {
  const { filteredRecords, allRecords } = usePlacements();
  const depts = getDepartmentSummary(filteredRecords);
  const [selectedDept, setSelectedDept] = useState('CSE');

  const deptTrend = getYearlySummary(allRecords.filter((r) => r.department === selectedDept));
  const detail = depts.find((d) => d.department === selectedDept) || depts[0];

  const columns = [
    { key: 'department', label: 'Department' },
    { key: 'totalStudents', label: 'Total' },
    { key: 'eligible', label: 'Eligible' },
    { key: 'placed', label: 'Placed' },
    { key: 'unplaced', label: 'Unplaced' },
    { key: 'placementPct', label: 'Placement %', render: (r) => `${r.placementPct}%` },
    { key: 'avgPackage', label: 'Avg (LPA)', render: (r) => `${r.avgPackage} LPA` },
    { key: 'highestPackage', label: 'Highest (LPA)', render: (r) => `${r.highestPackage} LPA` },
  ];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <ChartCard title="Department Placement Count" subtitle="Students placed across engineering branches">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={depts}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="department" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="placed" name="Placed Students" fill="#2563EB" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard title="Placement Distribution by Department" subtitle="Share of placed cohort">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={depts} dataKey="placed" nameKey="department" innerRadius={55} outerRadius={95} paddingAngle={3}>
                  {depts.map((entry, idx) => (
                    <Cell key={entry.department} fill={COLORS[idx % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>
      </div>

      <ChartCard
        title={`Department Spotlight: ${selectedDept}`}
        subtitle={detail ? `Placed: ${detail.placed} · Rate: ${detail.placementPct}% · Avg: ${detail.avgPackage} LPA` : ''}
        rightSlot={
          <select
            value={selectedDept}
            onChange={(e) => setSelectedDept(e.target.value)}
            className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700"
          >
            {depts.map((d) => (
              <option key={d.department} value={d.department}>{d.department}</option>
            ))}
          </select>
        }
      >
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={deptTrend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis dataKey="year" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="placed" name="Students Placed" stroke="#0D9488" strokeWidth={3} dot={{ r: 5 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </ChartCard>

      <DataTable columns={columns} rows={depts} pageSize={10} />
    </div>
  );
}
