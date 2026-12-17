import React from 'react';
import HeroBanner from '../components/HeroBanner';
import KpiCard from '../components/KpiCard';
import PlacementTrendsChart from '../components/PlacementTrendsChart';
import TopCompanies from '../components/TopCompanies';
import DepartmentDonut from '../components/DepartmentDonut';
import SalaryChart from '../components/SalaryChart';
import { KPI_METRICS } from '../data/mockData';

export default function Home() {
  return (
    <div className="space-y-4">
      <HeroBanner />

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {KPI_METRICS.map((m) => (
          <KpiCard key={m.id} metric={m} />
        ))}
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        <div className="lg:col-span-6">
          <PlacementTrendsChart />
        </div>
        <div className="lg:col-span-6 space-y-4">
          <TopCompanies />
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <DepartmentDonut />
            <SalaryChart />
          </div>
        </div>
      </div>
    </div>
  );
}
