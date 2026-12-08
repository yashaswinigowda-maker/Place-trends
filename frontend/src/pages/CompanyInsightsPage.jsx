import React, { useState } from 'react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import ChartCard from '../components/ChartCard';
import DataTable from '../components/DataTable';
import KpiCard from '../components/KpiCard';
import { Building2, Repeat, Sparkles } from 'lucide-react';
import { usePlacements } from '../context/PlacementContext';
import { getCompanySummary } from '../services/placementService';

export default function CompanyInsightsPage() {
  const { filteredRecords } = usePlacements();
  const [tierFilter, setTierFilter] = useState('ALL');
  const companies = getCompanySummary(filteredRecords);

  const repeatCount = companies.filter((c) => c.recruiterType === 'Repeat Recruiter').length;
  const newCount = companies.filter((c) => c.recruiterType === 'New Recruiter').length;
  const visible = tierFilter === 'ALL' ? companies : companies.filter((c) => c.recruiterType === tierFilter);

  const columns = [
    { key: 'companyName', label: 'Company' },
    { key: 'offers', label: 'Offers' },
    { key: 'avgPackage', label: 'Avg (LPA)', render: (r) => `${r.avgPackage} LPA` },
    { key: 'highestPackage', label: 'Highest (LPA)', render: (r) => `${r.highestPackage} LPA` },
    { key: 'departments', label: 'Departments' },
    { key: 'years', label: 'Recruitment Years' },
    { key: 'recruiterType', label: 'Category' },
  ];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <KpiCard title="Total Recruiting Companies" value={companies.length} subtitle="In active filter scope" icon={Building2} accent="navy" />
        <KpiCard title="Repeat Recruiters" value={repeatCount} subtitle="Multi-year hiring partners" icon={Repeat} accent="teal" />
        <KpiCard title="New Recruiters (2025)" value={newCount} subtitle="First-time visitors" icon={Sparkles} accent="blue" />
      </div>

      <ChartCard
        title="Top Recruiting Companies by Offers"
        subtitle="Ranked by total student offers"
        rightSlot={
          <select
            value={tierFilter}
            onChange={(e) => setTierFilter(e.target.value)}
            className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700"
          >
            <option value="ALL">All Recruiters</option>
            <option value="Repeat Recruiter">Repeat Recruiters</option>
            <option value="New Recruiter">New Recruiters</option>
          </select>
        }
      >
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={visible.slice(0, 10)} layout="vertical" margin={{ left: 30 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis type="number" />
              <YAxis type="category" dataKey="companyName" width={120} />
              <Tooltip />
              <Bar dataKey="offers" name="Offers" fill="#0F172A" radius={[0, 6, 6, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </ChartCard>

      <DataTable columns={columns} rows={visible} pageSize={10} />
    </div>
  );
}
