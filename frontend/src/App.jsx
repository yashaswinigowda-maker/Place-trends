import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { PlacementProvider } from './context/PlacementContext';
import DashboardLayout from './layouts/DashboardLayout';
import CompanyInsightsPage from './pages/CompanyInsightsPage';
import DepartmentAnalyticsPage from './pages/DepartmentAnalyticsPage';
import OverviewPage from './pages/OverviewPage';
import PlacementAnalyticsPage from './pages/PlacementAnalyticsPage';
import ReportsPage from './pages/ReportsPage';
import SalaryAnalysisPage from './pages/SalaryAnalysisPage';
import SettingsPage from './pages/SettingsPage';
import SkillsTrendsPage from './pages/SkillsTrendsPage';
import StudentOutcomesPage from './pages/StudentOutcomesPage';
import YearComparisonPage from './pages/YearComparisonPage';

export default function App() {
  return (
    <PlacementProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<DashboardLayout />}>
            <Route path="/" element={<OverviewPage />} />
            <Route path="/analytics" element={<PlacementAnalyticsPage />} />
            <Route path="/year-comparison" element={<YearComparisonPage />} />
            <Route path="/departments" element={<DepartmentAnalyticsPage />} />
            <Route path="/companies" element={<CompanyInsightsPage />} />
            <Route path="/salary" element={<SalaryAnalysisPage />} />
            <Route path="/outcomes" element={<StudentOutcomesPage />} />
            <Route path="/skills" element={<SkillsTrendsPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </PlacementProvider>
  );
}
