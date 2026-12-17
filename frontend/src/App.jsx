import React, { useState } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import AIChatPanel from './components/AIChatPanel';
import Home from './pages/Home';
import PlaceholderPage from './pages/PlaceholderPage';

export default function App() {
  const [darkMode, setDarkMode] = useState(true);

  return (
    <BrowserRouter>
      <div className={darkMode ? 'min-h-screen bg-gradient-to-br from-[#050816] via-[#0B1030] to-[#0E133B] text-white' : 'min-h-screen bg-slate-100 text-slate-900'}>
        <Navbar darkMode={darkMode} onToggleTheme={() => setDarkMode((v) => !v)} />

        <main className="mx-auto grid max-w-[1440px] grid-cols-1 gap-5 px-4 py-5 lg:grid-cols-12 lg:px-6">
          <div className="lg:col-span-9">
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/analytics" element={<PlaceholderPage title="Placement Analytics" description="Detailed 4-year placement trends and year-over-year comparisons for MIT Mysore." />} />
              <Route path="/companies" element={<PlaceholderPage title="Recruiting Companies" description="Directory of 150+ recruiting partners, offer counts, and hiring history." />} />
              <Route path="/students" element={<PlaceholderPage title="Student Outcomes" description="Aggregated student placement outcomes across cohorts." />} />
              <Route path="/departments" element={<PlaceholderPage title="Departments" description="Department-wise placement breakdown across CSE, ECE, ISE, and others." />} />
              <Route path="/salaries" element={<PlaceholderPage title="Salary Insights" description="Package distribution and compensation trends across cohorts." />} />
              <Route path="/ai-insights" element={<PlaceholderPage title="AI Insights" description="AI-powered placement intelligence and recruiter retention analysis." />} />
              <Route path="/about" element={<PlaceholderPage title="About PlaceTrends" description="AI-powered placement insights dashboard for MIT Mysore." />} />
            </Routes>
          </div>

          <aside className="lg:col-span-3">
            <AIChatPanel />
          </aside>
        </main>
      </div>
    </BrowserRouter>
  );
}
