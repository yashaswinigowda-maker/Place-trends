import React from 'react';
import { usePlacements } from '../context/PlacementContext';

export default function SettingsPage() {
  const { darkMode, setDarkMode, clearFilters, allRecords } = usePlacements();

  return (
    <div className="max-w-2xl space-y-6">
      <div className="rounded-xl border border-slate-200/80 bg-white p-6 shadow-sm text-slate-900">
        <h2 className="text-base font-bold">Dashboard Preferences</h2>
        <div className="mt-4 flex items-center justify-between border-b border-slate-100 pb-4">
          <div>
            <p className="text-sm font-semibold">Theme Mode</p>
            <p className="text-xs text-slate-500">Switch between light and dark enterprise surfaces.</p>
          </div>
          <button
            type="button"
            onClick={() => setDarkMode(!darkMode)}
            className="rounded-lg bg-slate-900 px-4 py-2 text-xs font-semibold text-white"
          >
            {darkMode ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
          </button>
        </div>

        <div className="mt-4 flex items-center justify-between">
          <div>
            <p className="text-sm font-semibold">Reset Global Filters</p>
            <p className="text-xs text-slate-500">Restore Academic Year, Department, and Search to defaults.</p>
          </div>
          <button
            type="button"
            onClick={clearFilters}
            className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            Reset Filters
          </button>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200/80 bg-white p-6 shadow-sm text-slate-900">
        <h3 className="text-sm font-bold">Data Source Architecture</h3>
        <p className="mt-1 text-xs text-slate-500">
          Currently loaded with <strong>{allRecords.length}</strong> anonymized DEMO records (2022–2025).
          Replace <code>src/data/demoPlacements.js</code> or wire <code>src/services/placementService.js</code> to your backend API for live institutional data.
        </p>
      </div>
    </div>
  );
}
