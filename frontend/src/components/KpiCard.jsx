import React from 'react';
import { motion } from 'framer-motion';
import { ArrowDownRight, ArrowUpRight } from 'lucide-react';
import { usePlacements } from '../context/PlacementContext';

export default function KpiCard({ title, value, subtitle, delta, icon: Icon, accent = 'blue' }) {
  const { darkMode } = usePlacements();
  const accentMap = {
    navy: 'bg-slate-900 text-white',
    blue: 'bg-blue-600 text-white',
    teal: 'bg-teal-600 text-white',
    indigo: 'bg-indigo-600 text-white',
    amber: 'bg-amber-600 text-white',
    rose: 'bg-rose-600 text-white',
  };

  const isPositive = typeof delta === 'number' ? delta >= 0 : true;

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      whileHover={{ y: -2 }}
      className={`rounded-xl border p-5 shadow-sm transition-shadow hover:shadow-md ${
        darkMode ? 'border-slate-800 bg-slate-900 text-slate-100' : 'border-slate-200/80 bg-white text-slate-900'
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className={`text-xs font-semibold uppercase tracking-wider ${darkMode ? 'text-slate-400' : 'text-slate-500'}`}>
            {title}
          </p>
          <p className="mt-2 text-2xl font-bold tracking-tight tabular-nums">{value}</p>
        </div>
        {Icon && (
          <span className={`inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-lg ${accentMap[accent] || accentMap.blue}`}>
            <Icon className="h-5 w-5" />
          </span>
        )}
      </div>

      <div className="mt-3 flex items-center justify-between gap-2 text-xs">
        <span className={darkMode ? 'text-slate-400' : 'text-slate-500'}>{subtitle}</span>
        {typeof delta === 'number' && (
          <span
            className={`inline-flex items-center gap-0.5 rounded-full px-2 py-0.5 font-semibold ${
              isPositive ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-700'
            }`}
          >
            {isPositive ? <ArrowUpRight className="h-3.5 w-3.5" /> : <ArrowDownRight className="h-3.5 w-3.5" />}
            {isPositive ? `+${delta}%` : `${delta}%`}
          </span>
        )}
      </div>
    </motion.div>
  );
}
