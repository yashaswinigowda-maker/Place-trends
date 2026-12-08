import React from 'react';
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import ChartCard from '../components/ChartCard';
import DataTable from '../components/DataTable';
import { usePlacements } from '../context/PlacementContext';
import { getOutcomeBreakdown } from '../services/placementService';

const COLORS = ['#0D9488', '#2563EB', '#F59E0B', '#64748B', '#EC4899'];

export default function StudentOutcomesPage() {
  const { filteredRecords } = usePlacements();
  const outcomes = getOutcomeBreakdown(filteredRecords);

  const columns = [
    { key: 'studentId', label: 'Student ID (Anonymized)' },
    { key: 'academicYear', label: 'Year' },
    { key: 'department', label: 'Department' },
    { key: 'eligibilityStatus', label: 'Eligibility' },
    { key: 'placementStatus', label: 'Outcome' },
    { key: 'companyName', label: 'Company' },
    { key: 'packageLpa', label: 'Package (LPA)', render: (r) => (r.packageLpa ? `${r.packageLpa} LPA` : '—') },
  ];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <ChartCard title="Student Outcome Distribution" subtitle="Placed, Unplaced, Higher Studies, Entrepreneurship & Not Eligible">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={outcomes} dataKey="count" nameKey="status" innerRadius={55} outerRadius={95} paddingAngle={3}>
                  {outcomes.map((entry, idx) => (
                    <Cell key={entry.status} fill={COLORS[idx % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard title="Outcome Counts" subtitle="Anonymized institutional student outcomes">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={outcomes}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="status" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" name="Students" fill="#0F172A" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>
      </div>

      <DataTable columns={columns} rows={filteredRecords} pageSize={12} />
    </div>
  );
}
