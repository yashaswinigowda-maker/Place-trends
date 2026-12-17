import React, { useState } from 'react';
import { NavLink } from 'react-router-dom';
import {
  BarChart3, Home, LineChart, Briefcase, Users, GraduationCap,
  IndianRupee, Sparkles, Info, Sun, Moon, Bell, ChevronDown, Menu, X,
} from 'lucide-react';

const NAV_ITEMS = [
  { to: '/', label: 'Home', icon: Home },
  { to: '/analytics', label: 'Analytics', icon: LineChart },
  { to: '/companies', label: 'Companies', icon: Briefcase },
  { to: '/students', label: 'Students', icon: Users },
  { to: '/departments', label: 'Departments', icon: GraduationCap },
  { to: '/salaries', label: 'Salaries', icon: IndianRupee },
  { to: '/ai-insights', label: 'AI Insights', icon: Sparkles, highlight: true },
  { to: '/about', label: 'About', icon: Info },
];

export default function Navbar({ darkMode, onToggleTheme }) {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <header className="sticky top-0 z-40 border-b border-white/10 bg-[#050816]/80 backdrop-blur-xl">
      <div className="mx-auto flex max-w-[1440px] items-center justify-between gap-3 px-4 py-3 lg:px-6">
        <NavLink to="/" className="flex items-center gap-2.5 shrink-0">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-purple-600 to-blue-500 text-white shadow-lg shadow-purple-500/30">
            <BarChart3 className="h-5 w-5" />
          </div>
          <div>
            <div className="text-base font-bold tracking-tight text-white">
              Place<span className="bg-gradient-to-r from-purple-400 to-cyan-400 bg-clip-text text-transparent">Trends</span>
            </div>
            <div className="text-[10px] text-slate-400">Explore • Analyse • Achieve</div>
          </div>
        </NavLink>

        <nav className="hidden xl:flex items-center gap-1">
          {NAV_ITEMS.map(({ to, label, icon: Icon, highlight }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-medium transition-all ${
                  isActive
                    ? 'bg-gradient-to-r from-purple-600 to-blue-500 text-white shadow-md shadow-purple-500/30'
                    : highlight
                    ? 'text-cyan-400 hover:bg-white/10'
                    : 'text-slate-300 hover:bg-white/10 hover:text-white'
                }`
              }
            >
              <Icon className="h-3.5 w-3.5" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="flex items-center gap-2.5 shrink-0">
          <button
            type="button"
            onClick={onToggleTheme}
            aria-label="Toggle theme"
            className="flex h-8 w-8 items-center justify-center rounded-full border border-white/10 bg-white/5 text-slate-200 hover:bg-white/10"
          >
            {darkMode ? <Sun className="h-4 w-4 text-amber-300" /> : <Moon className="h-4 w-4 text-indigo-400" />}
          </button>

          <button
            type="button"
            aria-label="Notifications"
            className="relative flex h-8 w-8 items-center justify-center rounded-full border border-white/10 bg-white/5 text-slate-200 hover:bg-white/10"
          >
            <Bell className="h-4 w-4" />
            <span className="absolute -right-0.5 -top-0.5 flex h-4 w-4 items-center justify-center rounded-full bg-rose-500 text-[10px] font-bold text-white">
              2
            </span>
          </button>

          <div className="hidden sm:flex items-center gap-2 rounded-full border border-white/10 bg-white/5 py-1 pl-1 pr-2.5">
            <span className="flex h-6 w-6 items-center justify-center rounded-full bg-gradient-to-br from-purple-500 to-blue-500 text-[10px] font-bold text-white">
              YT
            </span>
            <span className="text-xs font-medium text-slate-200">Yashaswini T Y</span>
            <ChevronDown className="h-3.5 w-3.5 text-slate-400" />
          </div>

          <button
            type="button"
            onClick={() => setMobileOpen((v) => !v)}
            aria-label="Toggle menu"
            className="xl:hidden flex h-8 w-8 items-center justify-center rounded-lg border border-white/10 bg-white/5 text-white"
          >
            {mobileOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <nav className="xl:hidden border-t border-white/10 bg-[#070B1E] px-4 py-3 grid grid-cols-2 gap-1.5">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-2 rounded-xl px-3 py-2 text-xs font-medium ${
                  isActive ? 'bg-gradient-to-r from-purple-600 to-blue-500 text-white' : 'text-slate-300 hover:bg-white/10'
                }`
              }
            >
              <Icon className="h-3.5 w-3.5" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
      )}
    </header>
  );
}
