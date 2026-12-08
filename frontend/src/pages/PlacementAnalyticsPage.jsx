import React from 'react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import ChartCard from '../components/ChartCard';
import DataTable from '../components/DataTable';
import { usePlacements } from '../context/PlacementContext';
import { getYearlySummary } from '../services/placementService';

export default function PlacementAnalyticsPage() {
  const { filteredRecords } = usePlacements();
  const yearly = getYearlySummary(filteredRecords);

  const columns = [
    { key: 'year', label: 'Academic Year' },
    { key: 'totalStudents', label: 'Total Students' },
    { key: 'eligible', label: 'Eligible' },
    { key: 'placed', label: 'Placed' },
    { key: 'placementPct', label: 'Placement %', render: (r) => `${r.placementPct}%` },
    { key: 'companies', label: 'Companies' },
    { key: 'avgPackage', label: 'Avg (LPA)', render: (r) => `${r.avgPackage} LPA` },
    { key: 'highestPackage', label: 'Highest (LPA)', render: (r) => `${r.highestPackage} LPA` },
  ];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <ChartCard title="Students Placed by Year" subtitle="Total placed students per cycle">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={yearly}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="year" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="placed" name="Placed" fill="#0F172A" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard title="Placement Percentage Growth" subtitle="Year-wise placement conversion rate (%)">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={yearly}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="year" />
                <YAxis domain={[0, 100]} />
                <Tooltip />
                <Line type="monotone" dataKey="placementPct" name="Placement %" stroke="#2563EB" strokeWidth={3} dot={{ r: 5 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard title="Average Salary Package Growth" subtitle="Annual average CTC in LPA">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={yearly}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="year" />
                <YAxis />
                <Tooltip />
                <Area type="monotone" dataKey="avgPackage" name="Avg Package (LPA)" stroke="#0D9488" fill="#CCFBF1" strokeWidth={2.5} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard title="Eligible vs Placed Students" subtitle="Cohort eligibility against placement conversions">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={yearly}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="year" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="eligible" name="Eligible" fill="#94A3B8" radius={[4, 4, 0, 0]} />
                <Bar dataKey="placed" name="Placed" fill="#0D9488" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>
      </div>

      <DataTable columns={columns} rows={yearly} pageSize={10} />
    </div>
  );
}
