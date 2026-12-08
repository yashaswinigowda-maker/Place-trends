import * as XLSX from 'xlsx';

function median(nums) {
  if (!nums.length) return 0;
  const sorted = [...nums].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 !== 0 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

export function filterRecords(records, { year = 'ALL', department = 'ALL', search = '' } = {}) {
  const q = search.trim().toLowerCase();
  return records.filter((r) => {
    if (year !== 'ALL' && r.academicYear !== year) return false;
    if (department !== 'ALL' && r.department !== department) return false;
    if (q) {
      const hay = `${r.studentId} ${r.department} ${r.academicYear} ${r.companyName || ''} ${r.placementStatus} ${(r.skills || []).join(' ')}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

export function computeKpis(records) {
  const totalStudents = records.length;
  const eligible = records.filter((r) => r.eligibilityStatus === 'Eligible');
  const placed = records.filter((r) => r.placementStatus === 'Placed');
  const unplaced = records.filter((r) => r.placementStatus === 'Unplaced');
  const packages = placed.map((r) => r.packageLpa).filter((p) => typeof p === 'number');
  const companies = new Set(placed.map((r) => r.companyName).filter(Boolean));

  const placementPct = eligible.length ? Number(((placed.length / eligible.length) * 100).toFixed(1)) : 0;
  const avgPackage = packages.length ? Number((packages.reduce((a, b) => a + b, 0) / packages.length).toFixed(2)) : 0;
  const highestPackage = packages.length ? Number(Math.max(...packages).toFixed(2)) : 0;
  const lowestPackage = packages.length ? Number(Math.min(...packages).toFixed(2)) : 0;
  const medianPackage = packages.length ? Number(median(packages).toFixed(2)) : 0;

  return {
    totalStudents,
    eligibleStudents: eligible.length,
    studentsPlaced: placed.length,
    studentsUnplaced: unplaced.length,
    placementPct,
    avgPackage,
    highestPackage,
    lowestPackage,
    medianPackage,
    totalCompanies: companies.size,
  };
}

export function getYearlySummary(records) {
  const years = [...new Set(records.map((r) => r.academicYear))].sort();
  return years.map((yr) => {
    const sub = records.filter((r) => r.academicYear === yr);
    const kpi = computeKpis(sub);
    return {
      year: yr,
      totalStudents: kpi.totalStudents,
      eligible: kpi.eligibleStudents,
      placed: kpi.studentsPlaced,
      unplaced: kpi.studentsUnplaced,
      placementPct: kpi.placementPct,
      avgPackage: kpi.avgPackage,
      highestPackage: kpi.highestPackage,
      companies: kpi.totalCompanies,
    };
  });
}

export function getDepartmentSummary(records) {
  const depts = [...new Set(records.map((r) => r.department))].sort();
  return depts
    .map((dept) => {
      const sub = records.filter((r) => r.department === dept);
      const kpi = computeKpis(sub);
      return {
        department: dept,
        totalStudents: kpi.totalStudents,
        eligible: kpi.eligibleStudents,
        placed: kpi.studentsPlaced,
        unplaced: kpi.studentsUnplaced,
        placementPct: kpi.placementPct,
        avgPackage: kpi.avgPackage,
        highestPackage: kpi.highestPackage,
      };
    })
    .sort((a, b) => b.placed - a.placed);
}

export function getCompanySummary(records) {
  const placed = records.filter((r) => r.placementStatus === 'Placed' && r.companyName);
  const byComp = {};
  placed.forEach((r) => {
    if (!byComp[r.companyName]) byComp[r.companyName] = [];
    byComp[r.companyName].push(r);
  });

  const latestYear = '2025';
  return Object.entries(byComp)
    .map(([company, rows]) => {
      const pkgs = rows.map((r) => r.packageLpa).filter((p) => typeof p === 'number');
      const years = [...new Set(rows.map((r) => r.academicYear))].sort();
      const depts = [...new Set(rows.map((r) => r.department))].sort();
      return {
        companyName: company,
        offers: rows.length,
        avgPackage: pkgs.length ? Number((pkgs.reduce((a, b) => a + b, 0) / pkgs.length).toFixed(2)) : 0,
        highestPackage: pkgs.length ? Number(Math.max(...pkgs).toFixed(2)) : 0,
        departments: depts.join(', '),
        years: years.join(', '),
        yearCount: years.length,
        recruiterType: years.length >= 2 ? 'Repeat Recruiter' : years[0] === latestYear ? 'New Recruiter' : 'Single-Year',
      };
    })
    .sort((a, b) => b.offers - a.offers);
}

export function getSalaryHistogram(records) {
  const pkgs = records.filter((r) => r.placementStatus === 'Placed' && r.packageLpa).map((r) => r.packageLpa);
  const buckets = [
    { range: '3–6 LPA', min: 0, max: 6, count: 0 },
    { range: '6–9 LPA', min: 6, max: 9, count: 0 },
    { range: '9–12 LPA', min: 9, max: 12, count: 0 },
    { range: '12–16 LPA', min: 12, max: 16, count: 0 },
    { range: '16+ LPA', min: 16, max: 999, count: 0 },
  ];
  pkgs.forEach((p) => {
    const b = buckets.find((x) => p >= x.min && p < x.max);
    if (b) b.count += 1;
  });
  return buckets;
}

export function getOutcomeBreakdown(records) {
  const counts = {};
  records.forEach((r) => {
    counts[r.placementStatus] = (counts[r.placementStatus] || 0) + 1;
  });
  return Object.entries(counts).map(([status, count]) => ({ status, count }));
}

export function getSkillsSummary(records) {
  const placed = records.filter((r) => r.placementStatus === 'Placed');
  const counts = {};
  placed.forEach((r) => {
    (r.skills || []).forEach((sk) => {
      counts[sk] = (counts[sk] || 0) + 1;
    });
  });
  return Object.entries(counts)
    .map(([skill, demand]) => ({ skill, demand }))
    .sort((a, b) => b.demand - a.demand);
}

export function exportToExcel(rows, filename = 'placetrends_report.xlsx') {
  const ws = XLSX.utils.json_to_sheet(rows);
  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws, 'PlaceTrends');
  XLSX.writeFile(wb, filename);
}
