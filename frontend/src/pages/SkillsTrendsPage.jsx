import React from 'react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import ChartCard from '../components/ChartCard';
import DataTable from '../components/DataTable';
import { usePlacements } from '../context/PlacementContext';
import { getSkillsSummary } from '../services/placementService';

export default function SkillsTrendsPage() {
  const { filteredRecords } = usePlacements();
  const skills = getSkillsSummary(filteredRecords);

  const columns = [
    { key: 'skill', label: 'Technical Skill' },
    { key: 'demand', label: 'Recruiter Offer Mentions (DEMO DATA)' },
  ];

  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs font-medium text-amber-900">
        <strong>Note (DEMO DATA):</strong> Technical skill tags below are derived from the sample four-year dataset for demonstration until live recruiter skill feeds are connected.
      </div>

      <ChartCard title="Top 10 Most Demanded Technical Skills" subtitle="Ranked by placement offer occurrences">
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={skills.slice(0, 10)} layout="vertical" margin={{ left: 25 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis type="number" />
              <YAxis type="category" dataKey="skill" width={110} />
              <Tooltip />
              <Bar dataKey="demand" name="Offers Requiring Skill" fill="#0D9488" radius={[0, 6, 6, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </ChartCard>

      <DataTable columns={columns} rows={skills} pageSize={10} />
    </div>
  );
}
