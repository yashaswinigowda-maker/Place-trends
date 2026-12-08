import React from 'react';
import { usePlacements } from '../context/PlacementContext';

export default function ChartCard({ title, subtitle, rightSlot, children }) {
  const { darkMode } = usePlacements();
  return (
    <div
      className={`rounded-xl border p-5 shadow-sm ${
        darkMode ? 'border-slate-800 bg-slate-900 text-slate-100' : 'border-slate-200/80 bg-white text-slate-900'
      }`}
    >
      <div className="mb-4 flex flex-wrap items-start justify-between gap-2">
        <div>
          <h3 className="text-base font-bold">{title}</h3>
          {subtitle && (
            <p className={`text-xs ${darkMode ? 'text-slate-400' : 'text-slate-500'}`}>{subtitle}</p>
          )}
        </div>
        {rightSlot}
      </div>
      <div className="w-full">{children}</div>
    </div>
  );
}
