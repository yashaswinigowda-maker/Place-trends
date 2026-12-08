import React, { createContext, useContext, useMemo, useState } from 'react';
import { DEMO_PLACEMENTS } from '../data/demoPlacements';
import { computeKpis, filterRecords } from '../services/placementService';

const PlacementContext = createContext(null);

export function PlacementProvider({ children }) {
  const [year, setYear] = useState('ALL');
  const [department, setDepartment] = useState('ALL');
  const [search, setSearch] = useState('');
  const [darkMode, setDarkMode] = useState(false);

  const filteredRecords = useMemo(
    () => filterRecords(DEMO_PLACEMENTS, { year, department, search }),
    [year, department, search]
  );

  const kpis = useMemo(() => computeKpis(filteredRecords), [filteredRecords]);

  const clearFilters = () => {
    setYear('ALL');
    setDepartment('ALL');
    setSearch('');
  };

  return (
    <PlacementContext.Provider
      value={{
        allRecords: DEMO_PLACEMENTS,
        filteredRecords,
        kpis,
        year,
        setYear,
        department,
        setDepartment,
        search,
        setSearch,
        darkMode,
        setDarkMode,
        clearFilters,
      }}
    >
      {children}
    </PlacementContext.Provider>
  );
}

export function usePlacements() {
  const ctx = useContext(PlacementContext);
  if (!ctx) throw new Error('usePlacements must be used inside PlacementProvider');
  return ctx;
}
