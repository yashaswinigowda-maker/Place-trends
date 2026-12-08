import React from 'react';
import {
  Award,
  Building2,
  CheckCircle2,
  Percent,
  TrendingUp,
  UserCheck,
  Users,
  UserX,
} from 'lucide-react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import ChartCard from '../components/ChartCard';
import KpiCard from '../components/KpiCard';
import { usePlacements } from '../context/PlacementContext';
import { getDepartmentSummary, getYearlySummary } from '../services/placementService';

export default function OverviewPage() {
  const { filteredRecords, kpis } = usePlacements();
  const yearly = getYearlySummary(filteredRecords);
  const depts = getDepartmentSummary(filteredRecords);

  let yoyPlacedDelta;
  let yoyPkgDelta;
  if (yearly.length >= 2) {
    const prev = yearly[yearly.length - 2];
    const curr = yearly[yearly.length - 1];
    yoyPlacedDelta = prev.placed ? Number((((curr.placed - prev.placed) / prev.placed) * 100).toFixed(1)) : 0;
    yoyPkgDelta = prev.avgPackage ? Number((((curr.avgPackage - prev.avgPackage) / prev.avgPackage) * 100).toFixed(1)) : 0;
  }

  return (
    <div className="space-y-6">
      {/* 4 Major KPIs */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard title="Total Students" value={kpis.totalStudents} subtitle={`${kpis.eligibleStudents} eligible`} icon={Users} accent="navy" />
        <KpiCard title="Students Placed" value={kpis.studentsPlaced} subtitle="Across active filters" delta={yoyPlacedDelta} icon={UserCheck} accent="blue" />
        <KpiCard title="Placement Percentage" value={`${kpis.placementPct}%`} subtitle="Placed / Eligible" icon={Percent} accent="teal" />
        <KpiCard title="Average Package" value={`${kpis.avgPackage} LPA`} subtitle="Mean offered CTC" delta={yoyPkgDelta} icon={TrendingUp} accent="indigo" />
      </div>

      {/* 4 Additional KPIs */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard title="Highest Package" value={`${kpis.highestPackage} LPA`} subtitle="Peak offer in scope" icon={Award} accent="teal" />
        <KpiCard title="Median Package" value={`${kpis.medianPackage} LPA`} subtitle="50th percentile CTC" icon={CheckCircle2} accent="blue" />
        <KpiCard title="Recruiting Companies" value={kpis.totalCompanies} subtitle="Active hiring partners" icon={Building2} accent="navy" />
        <KpiCard title="Students Unplaced" value={kpis.studentsUnplaced} subtitle="Eligible & seeking" icon={UserX} accent="amber" />
      </div>

      {/* Overview Charts */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <ChartCard title="Students Placed by Academic Year" subtitle="Four-year placement progression (2022–2025)">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={yearly}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="year" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="placed" name="Students Placed" fill="#2563EB" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard title="Average Package Growth (LPA)" subtitle="Annual mean compensation trend">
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
      </div>

      <ChartCard title="Department Placement Overview" subtitle="Placed vs. Eligible students across departments">
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={depts}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis dataKey="department" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="eligible" name="Eligible" fill="#94A3B8" radius={[4, 4, 0, 0]} />
              <Bar dataKey="placed" name="Placed" fill="#0F172A" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </ChartCard>
    </div>
  );
}
