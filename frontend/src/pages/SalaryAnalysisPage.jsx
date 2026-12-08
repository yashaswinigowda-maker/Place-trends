import React from 'react';
import { Award, ArrowDown, BarChart2, TrendingUp } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import ChartCard from '../components/ChartCard';
import KpiCard from '../components/KpiCard';
import { usePlacements } from '../context/PlacementContext';
import { getDepartmentSummary, getSalaryHistogram, getYearlySummary } from '../services/placementService';

export default function SalaryAnalysisPage() {
  const { filteredRecords, kpis } = usePlacements();
  const hist = getSalaryHistogram(filteredRecords);
  const yearly = getYearlySummary(filteredRecords);
  const depts = getDepartmentSummary(filteredRecords);

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard title="Highest Package" value={`${kpis.highestPackage} LPA`} subtitle="Maximum offered CTC" icon={Award} accent="teal" />
        <KpiCard title="Average Package" value={`${kpis.avgPackage} LPA`} subtitle="Mean CTC in scope" icon={TrendingUp} accent="blue" />
        <KpiCard title="Median Package" value={`${kpis.medianPackage} LPA`} subtitle="50th percentile CTC" icon={BarChart2} accent="navy" />
        <KpiCard title="Lowest Package" value={`${kpis.lowestPackage} LPA`} subtitle="Entry-level CTC" icon={ArrowDown} accent="amber" />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <ChartCard title="Salary Distribution Histogram (LPA)" subtitle="Offer counts across compensation bands">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={hist}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="range" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" name="Offers" fill="#2563EB" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard title="Year-wise Average Salary Growth" subtitle="Mean package progression in LPA">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={yearly}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="year" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="avgPackage" name="Avg LPA" stroke="#0D9488" strokeWidth={3} dot={{ r: 5 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>
      </div>

      <ChartCard title="Department-wise Package Comparison" subtitle="Average vs. Highest package (LPA)">
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={depts}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis dataKey="department" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="avgPackage" name="Avg (LPA)" fill="#0D9488" radius={[4, 4, 0, 0]} />
              <Bar dataKey="highestPackage" name="Highest (LPA)" fill="#0F172A" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </ChartCard>
    </div>
  );
}
