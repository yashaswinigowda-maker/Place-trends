/**
 * Mock data for PlaceTrends MIT Mysore Placement Dashboard.
 * Structured so a real backend/LLM API can be swapped in cleanly later.
 */

export const KPI_METRICS = [
  {
    id: 'placed',
    label: 'Total Students Placed',
    value: 892,
    suffix: '',
    delta: '+12.5%',
    icon: 'users',
    accent: 'from-purple-500 to-indigo-500',
    stroke: '#A855F7',
    sparkline: [520, 610, 740, 790, 845, 892],
  },
  {
    id: 'recruiters',
    label: 'Top Recruiters',
    value: 150,
    suffix: '+',
    delta: '+8.3%',
    icon: 'briefcase',
    accent: 'from-blue-500 to-cyan-500',
    stroke: '#3B82F6',
    sparkline: [95, 110, 122, 134, 142, 150],
  },
  {
    id: 'highest',
    label: 'Highest Package',
    value: 48,
    suffix: ' LPA',
    delta: '+20.0%',
    icon: 'indian-rupee',
    accent: 'from-teal-500 to-cyan-400',
    stroke: '#14B8A6',
    sparkline: [24, 28, 32, 38, 40, 48],
  },
  {
    id: 'average',
    label: 'Average Package',
    value: 7.24,
    decimals: 2,
    suffix: ' LPA',
    delta: '+10.1%',
    icon: 'star',
    accent: 'from-amber-400 to-pink-500',
    stroke: '#D946EF',
    sparkline: [5.4, 5.8, 6.1, 6.5, 6.9, 7.24],
  },
];

export const PLACEMENT_TRENDS = [
  { year: '2022-23', placementPct: 78.5, companies: 63 },
  { year: '2023-24', placementPct: 81.2, companies: 68 },
  { year: '2024-25', placementPct: 84.7, companies: 78 },
  { year: '2025-26', placementPct: 87.1, companies: 86 },
];

export const TOP_COMPANIES = [
  { name: 'Google', offers: 28, color: 'from-blue-500 to-emerald-400', short: 'G' },
  { name: 'Microsoft', offers: 24, color: 'from-sky-500 to-indigo-500', short: 'M' },
  { name: 'Amazon', offers: 22, color: 'from-amber-500 to-orange-500', short: 'a' },
  { name: 'TCS', offers: 20, color: 'from-pink-500 to-purple-500', short: 'tcs' },
  { name: 'Infosys', offers: 18, color: 'from-cyan-500 to-blue-600', short: 'In' },
];

export const DEPARTMENT_DATA = [
  { name: 'CSE', value: 38, color: '#8B5CF6' },
  { name: 'ECE', value: 32, color: '#14B8A6' },
  { name: 'ISE', value: 18, color: '#3B82F6' },
  { name: 'Others', value: 12, color: '#F59E0B' },
];

export const SALARY_DISTRIBUTION = [
  { bucket: '0-5 LPA', count: 140 },
  { bucket: '5-10 LPA', count: 295 },
  { bucket: '10-15 LPA', count: 365 },
  { bucket: '15-20 LPA', count: 185 },
  { bucket: '>20 LPA', count: 95 },
];

export const QUICK_CHIPS = [
  "What's the average package?",
  'Top recruiters this year?',
  'CSE placement trend?',
  'Show me placement stats',
];

export const API_BASE_URL = import.meta.env.VITE_API_URL || '';

/**
 * Pluggable AI response generator.
 * Replace this body with a fetch(`${API_BASE_URL}/api/ask`) when ready.
 */
export async function getAIResponse(query) {
  const q = (query || '').toLowerCase();
  await new Promise((r) => setTimeout(r, 450));

  if (q.includes('average') || q.includes('package') || q.includes('salary')) {
    return 'The average package is 7.24 LPA (+10.1% YoY), with the highest package at 48 LPA (+20.0%). Most offers fall in the 10–15 LPA and 5–10 LPA brackets.';
  }
  if (q.includes('recruiter') || q.includes('compan')) {
    return 'Top recruiting companies this year include Google (28 offers), Microsoft (24 offers), Amazon (22 offers), TCS (20 offers), and Infosys (18 offers) among 150+ total recruiters.';
  }
  if (q.includes('cse') || q.includes('department')) {
    return 'CSE leads department-wise placements with 38% of offers, followed by ECE (32%), ISE (18%), and Others (12%).';
  }
  return 'MIT Mysore recorded 892 students placed (+12.5%) across 150+ recruiters, with placement rate rising from 78.5% (2022-23) to 87.1% (2025-26).';
}
