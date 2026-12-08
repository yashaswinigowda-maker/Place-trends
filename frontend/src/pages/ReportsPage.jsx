import React from 'react';
import { FileSpreadsheet, Printer } from 'lucide-react';
import DataTable from '../components/DataTable';
import { usePlacements } from '../context/PlacementContext';
import {
  exportToExcel,
  getCompanySummary,
  getDepartmentSummary,
  getYearlySummary,
} from '../services/placementService';

export default function ReportsPage() {
  const { filteredRecords, kpis } = usePlacements();
  const yearly = getYearlySummary(filteredRecords);
  const depts = getDepartmentSummary(filteredRecords);
  const companies = getCompanySummary(filteredRecords);

  return (
    <div className="space-y-6">
      <div className="no-print flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200/80 bg-white p-5 shadow-sm text-slate-900">
        <div>
          <h2 className="text-base font-bold">Institutional Placement Reports</h2>
          <p className="text-xs text-slate-500">Export filtered DEMO DATA to Excel (.xlsx) or print-friendly PDF.</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => exportToExcel(filteredRecords, 'placetrends_placement_records.xlsx')}
            className="inline-flex items-center gap-2 rounded-lg bg-teal-600 px-4 py-2 text-xs font-semibold text-white hover:bg-teal-700"
          >
            <FileSpreadsheet className="h-4 w-4" />
            Export Excel (.xlsx)
          </button>
          <button
            type="button"
            onClick={() => window.print()}
            className="inline-flex items-center gap-2 rounded-lg bg-slate-900 px-4 py-2 text-xs font-semibold text-white hover:bg-slate-800"
          >
            <Printer className="h-4 w-4" />
            Print / Save PDF
          </button>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200/80 bg-white p-6 shadow-sm text-slate-900">
        <h3 className="text-lg font-bold">Four-Year Executive Summary (DEMO DATA)</h3>
        <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
          <div><span className="text-xs text-slate-500">Total Students</span><p className="text-xl font-bold">{kpis.totalStudents}</p></div>
          <div><span className="text-xs text-slate-500">Placed</span><p className="text-xl font-bold">{kpis.studentsPlaced} ({kpis.placementPct}%)</p></div>
          <div><span className="text-xs text-slate-500">Avg / Highest</span><p className="text-xl font-bold">{kpis.avgPackage} / {kpis.highestPackage} LPA</p></div>
          <div><span className="text-xs text-slate-500">Companies</span><p className="text-xl font-bold">{kpis.totalCompanies}</p></div>
        </div>
      </div>

      <DataTable
        columns={[
          { key: 'year', label: 'Year' },
          { key: 'eligible', label: 'Eligible' },
          { key: 'placed', label: 'Placed' },
          { key: 'placementPct', label: 'Placement %', render: (r) => `${r.placementPct}%` },
          { key: 'avgPackage', label: 'Avg (LPA)' },
          { key: 'highestPackage', label: 'Highest (LPA)' },
        ]}
        rows={yearly}
        pageSize={10}
      />

      <DataTable
        columns={[
          { key: 'department', label: 'Department' },
          { key: 'placed', label: 'Placed' },
          { key: 'placementPct', label: 'Placement %', render: (r) => `${r.placementPct}%` },
          { key: 'avgPackage', label: 'Avg (LPA)' },
        ]}
        rows={depts}
        pageSize={10}
      />

      <DataTable
        columns={[
          { key: 'companyName', label: 'Company' },
          { key: 'offers', label: 'Offers' },
          { key: 'avgPackage', label: 'Avg (LPA)' },
          { key: 'highestPackage', label: 'Highest (LPA)' },
        ]}
        rows={companies}
        pageSize={10}
      />
    </div>
  );
}
