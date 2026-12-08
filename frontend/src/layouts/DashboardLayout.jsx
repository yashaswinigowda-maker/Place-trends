import React, { useState } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import {
  BarChart3,
  Bell,
  Building2,
  CalendarRange,
  Cpu,
  FileDown,
  GitCompare,
  GraduationCap,
  LayoutDashboard,
  Menu,
  Moon,
  Search,
  Settings,
  Sun,
  UserCheck,
  Wallet,
  X,
} from 'lucide-react';
import { ACADEMIC_YEARS, DEPARTMENTS } from '../data/demoPlacements';
import { usePlacements } from '../context/PlacementContext';

const NAV_ITEMS = [
  { path: '/', label: 'Overview', icon: LayoutDashboard },
  { path: '/analytics', label: 'Placement Analytics', icon: BarChart3 },
  { path: '/year-comparison', label: 'Year-wise Comparison', icon: GitCompare },
  { path: '/departments', label: 'Department Analytics', icon: GraduationCap },
  { path: '/companies', label: 'Company Insights', icon: Building2 },
  { path: '/salary', label: 'Salary & Package Analysis', icon: Wallet },
  { path: '/outcomes', label: 'Student Outcomes', icon: UserCheck },
  { path: '/skills', label: 'Skills & Industry Trends', icon: Cpu },
  { path: '/reports', label: 'Reports & Downloads', icon: FileDown },
  { path: '/settings', label: 'Settings', icon: Settings },
];

export default function DashboardLayout() {
  const { year, setYear, department, setDepartment, search, setSearch, darkMode, setDarkMode, clearFilters, filteredRecords } =
    usePlacements();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const location = useLocation();

  const currentNav = NAV_ITEMS.find((n) => n.path === location.pathname) || NAV_ITEMS[0];

  const SidebarContent = () => (
    <div className="flex h-full flex-col justify-between bg-[#0F172A] text-slate-200">
      <div>
        <div className="flex h-16 items-center justify-between border-b border-slate-800 px-4">
          <div className="flex items-center gap-2.5 overflow-hidden">
            <span className="inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-teal-600 text-white">
              <CalendarRange className="h-5 w-5" />
            </span>
            {!collapsed && (
              <div>
                <div className="text-base font-bold leading-tight text-white">PlaceTrends</div>
                <div className="text-[11px] text-slate-400">Placement Intelligence</div>
              </div>
            )}
          </div>
          <button
            type="button"
            onClick={() => setCollapsed(!collapsed)}
            className="hidden rounded-md p-1 text-slate-400 hover:bg-slate-800 hover:text-white lg:inline-flex"
            aria-label="Toggle sidebar"
          >
            <Menu className="h-4 w-4" />
          </button>
        </div>

        <nav className="space-y-1 p-3">
          {NAV_ITEMS.map(({ path, label, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                  isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              {!collapsed && <span className="truncate">{label}</span>}
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="border-t border-slate-800 p-4">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-slate-800 text-xs font-bold text-teal-400">
            PO
          </div>
          {!collapsed && (
            <div className="min-w-0">
              <p className="truncate text-xs font-semibold text-white">Placement Officer</p>
              <p className="truncate text-[11px] text-slate-400">Admin · Demo Workspace</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );

  return (
    <div className={`flex min-h-screen ${darkMode ? 'bg-slate-950 text-slate-100' : 'bg-[#F8FAFC] text-slate-900'}`}>
      {/* Desktop Sidebar */}
      <aside className={`hidden shrink-0 transition-all duration-200 lg:block ${collapsed ? 'w-[72px]' : 'w-64'}`}>
        <div className="sticky top-0 h-screen">
          <SidebarContent />
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="w-64">
            <SidebarContent />
          </div>
          <div className="flex-1 bg-black/50" onClick={() => setMobileOpen(false)} />
        </div>
      )}

      {/* Main Content */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header
          className={`sticky top-0 z-30 border-b px-4 py-3 backdrop-blur-md lg:px-6 ${
            darkMode ? 'border-slate-800 bg-slate-900/90' : 'border-slate-200 bg-white/90'
          }`}
        >
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() => setMobileOpen(!mobileOpen)}
                className="rounded-lg border border-slate-300/60 p-2 lg:hidden"
                aria-label="Open menu"
              >
                {mobileOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
              </button>
              <div>
                <div className={`text-xs ${darkMode ? 'text-slate-400' : 'text-slate-500'}`}>
                  PlaceTrends / <span className="font-semibold text-blue-600">{currentNav.label}</span>
                </div>
                <h1 className="text-base font-bold sm:text-lg">{currentNav.label}</h1>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <div className="relative">
                <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-slate-400" />
                <input
                  type="search"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Search ID, company, skill..."
                  className={`w-44 rounded-lg border py-1.5 pl-8 pr-3 text-xs focus:border-blue-500 focus:outline-none sm:w-56 ${
                    darkMode ? 'border-slate-700 bg-slate-800 text-slate-100' : 'border-slate-200 bg-slate-50 text-slate-900'
                  }`}
                />
              </div>

              <select
                value={year}
                onChange={(e) => setYear(e.target.value)}
                aria-label="Academic year filter"
                className={`rounded-lg border px-2.5 py-1.5 text-xs font-medium ${
                  darkMode ? 'border-slate-700 bg-slate-800 text-slate-100' : 'border-slate-200 bg-white text-slate-700'
                }`}
              >
                <option value="ALL">All Years (2022–25)</option>
                {ACADEMIC_YEARS.map((y) => (
                  <option key={y} value={y}>
                    {y}
                  </option>
                ))}
              </select>

              <select
                value={department}
                onChange={(e) => setDepartment(e.target.value)}
                aria-label="Department filter"
                className={`rounded-lg border px-2.5 py-1.5 text-xs font-medium ${
                  darkMode ? 'border-slate-700 bg-slate-800 text-slate-100' : 'border-slate-200 bg-white text-slate-700'
                }`}
              >
                <option value="ALL">All Departments</option>
                {DEPARTMENTS.map((d) => (
                  <option key={d} value={d}>
                    {d}
                  </option>
                ))}
              </select>

              {(year !== 'ALL' || department !== 'ALL' || search) && (
                <button
                  type="button"
                  onClick={clearFilters}
                  className="rounded-lg bg-slate-200/70 px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-300"
                >
                  Reset
                </button>
              )}

              <div className="relative">
                <button
                  type="button"
                  onClick={() => setNotifOpen(!notifOpen)}
                  className={`rounded-lg border p-1.5 ${darkMode ? 'border-slate-700 hover:bg-slate-800' : 'border-slate-200 hover:bg-slate-100'}`}
                  aria-label="Notifications"
                >
                  <Bell className="h-4 w-4" />
                </button>
                {notifOpen && (
                  <div
                    className={`absolute right-0 mt-2 w-64 rounded-xl border p-3 text-xs shadow-lg ${
                      darkMode ? 'border-slate-700 bg-slate-900 text-slate-200' : 'border-slate-200 bg-white text-slate-700'
                    }`}
                  >
                    <p className="font-bold">Workspace Status</p>
                    <p className="mt-1 text-slate-500">Showing {filteredRecords.length} anonymized DEMO records across 2022–2025.</p>
                  </div>
                )}
              </div>

              <button
                type="button"
                onClick={() => setDarkMode(!darkMode)}
                className={`rounded-lg border p-1.5 ${darkMode ? 'border-slate-700 hover:bg-slate-800' : 'border-slate-200 hover:bg-slate-100'}`}
                aria-label="Toggle theme"
              >
                {darkMode ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4" />}
              </button>
            </div>
          </div>

          <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-[11px]">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-100 px-2.5 py-0.5 font-semibold text-amber-800">
              DEMO DATA · Sample 4-year anonymized dataset (ready for institutional CSV/API import)
            </span>
            <span className={darkMode ? 'text-slate-400' : 'text-slate-500'}>
              Active Records: <strong>{filteredRecords.length}</strong>
            </span>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
