/**
 * DEMO DATA — Anonymized 4-Year Placement Dataset (2022–2025)
 * Designed to mirror real institutional CSV/Excel imports cleanly.
 */

export const DEPARTMENTS = ['CSE', 'ISE', 'ECE', 'MECH', 'CIVIL', 'EEE'];
export const ACADEMIC_YEARS = ['2022', '2023', '2024', '2025'];

const COMPANIES = [
  { name: 'TCS Digital', baseLpa: 7.2, depts: ['CSE', 'ISE', 'ECE', 'EEE'], skills: ['Java', 'SQL', 'Spring Boot', 'React'], years: ['2022', '2023', '2024', '2025'] },
  { name: 'Infosys', baseLpa: 5.4, depts: ['CSE', 'ISE', 'ECE', 'EEE', 'MECH'], skills: ['Python', 'SQL', 'Java', 'HTML/CSS'], years: ['2022', '2023', '2024', '2025'] },
  { name: 'Accenture', baseLpa: 6.5, depts: ['CSE', 'ISE', 'ECE', 'MECH'], skills: ['Cloud', 'Python', 'SQL', 'JavaScript'], years: ['2022', '2023', '2024', '2025'] },
  { name: 'IBM', baseLpa: 8.5, depts: ['CSE', 'ISE', 'ECE'], skills: ['Cloud', 'Docker', 'Python', 'React'], years: ['2022', '2023', '2024', '2025'] },
  { name: 'Bosch Global', baseLpa: 7.8, depts: ['ECE', 'EEE', 'MECH', 'CSE'], skills: ['Embedded C', 'C++', 'MATLAB', 'Python'], years: ['2022', '2023', '2024', '2025'] },
  { name: 'Cognizant', baseLpa: 5.8, depts: ['CSE', 'ISE', 'ECE'], skills: ['Java', 'SQL', 'Angular', 'AWS'], years: ['2022', '2023', '2024'] },
  { name: 'L&T', baseLpa: 6.4, depts: ['CIVIL', 'MECH', 'EEE'], skills: ['AutoCAD', 'STAAD.Pro', 'Project Mgmt'], years: ['2022', '2023', '2024', '2025'] },
  { name: 'Deloitte', baseLpa: 9.2, depts: ['CSE', 'ISE', 'ECE'], skills: ['Data Analytics', 'Python', 'SQL', 'Power BI'], years: ['2023', '2024', '2025'] },
  { name: 'Mercedes-Benz R&D', baseLpa: 11.4, depts: ['CSE', 'ECE', 'MECH'], skills: ['C++', 'ROS', 'Python', 'Embedded C'], years: ['2023', '2024', '2025'] },
  { name: 'Atlassian', baseLpa: 18.5, depts: ['CSE', 'ISE'], skills: ['TypeScript', 'React', 'Node.js', 'System Design'], years: ['2024', '2025'] },
  { name: 'NVIDIA', baseLpa: 16.2, depts: ['CSE', 'ECE'], skills: ['C++', 'CUDA', 'Python', 'Deep Learning'], years: ['2025'] },
  { name: 'Razorpay', baseLpa: 14.0, depts: ['CSE', 'ISE'], skills: ['Go', 'React', 'PostgreSQL', 'AWS'], years: ['2025'] },
];

const DEPT_OFFSETS = { CSE: 1.8, ISE: 1.3, ECE: 0.7, EEE: 0.2, MECH: -0.2, CIVIL: -0.5 };
const YEAR_OFFSETS = { '2022': 0.0, '2023': 0.6, '2024': 1.1, '2025': 1.7 };

function seededRand(seed) {
  const x = Math.sin(seed * 9301 + 49297) * 233280;
  return x - Math.floor(x);
}

function generateDemoDataset() {
  const records = [];
  let seq = 1001;

  ACADEMIC_YEARS.forEach((year, yIdx) => {
    DEPARTMENTS.forEach((dept, dIdx) => {
      const cohortSize = dept === 'CSE' || dept === 'ECE' ? 24 : dept === 'ISE' ? 20 : 16;
      for (let i = 0; i < cohortSize; i += 1) {
        const seed = yIdx * 1000 + dIdx * 100 + i + 1;
        const r1 = seededRand(seed);
        const r2 = seededRand(seed + 77);
        const eligible = r1 > 0.10; // ~90% eligible

        let placementStatus = 'Not Eligible';
        let companyName = null;
        let packageLpa = null;
        let recruitmentDate = null;
        let skills = [];

        if (eligible) {
          const placeProb = dept === 'CSE' || dept === 'ISE' ? 0.84 : dept === 'ECE' ? 0.76 : 0.64;
          if (r2 < placeProb + yIdx * 0.02) {
            placementStatus = 'Placed';
            const eligibleCompanies = COMPANIES.filter(
              (c) => c.years.includes(year) && c.depts.includes(dept)
            );
            const chosen = eligibleCompanies[Math.floor(seededRand(seed + 19) * eligibleCompanies.length)] || COMPANIES[0];
            companyName = chosen.name;
            const noise = (seededRand(seed + 31) - 0.5) * 1.6;
            packageLpa = Number(
              Math.max(3.6, chosen.baseLpa + (DEPT_OFFSETS[dept] || 0) + (YEAR_OFFSETS[year] || 0) + noise).toFixed(2)
            );
            const month = String((i % 8) + 2).padStart(2, '0');
            const day = String(((i * 3) % 25) + 1).padStart(2, '0');
            recruitmentDate = `${year}-${month}-${day}`;
            skills = chosen.skills;
          } else if (r2 < placeProb + 0.10) {
            placementStatus = 'Higher Studies';
          } else if (r2 > 0.96) {
            placementStatus = 'Entrepreneurship';
          } else {
            placementStatus = 'Unplaced';
          }
        }

        records.push({
          studentId: `PT-${year}-${dept}-${seq++}`,
          academicYear: year,
          department: dept,
          eligibilityStatus: eligible ? 'Eligible' : 'Not Eligible',
          placementStatus,
          companyName,
          packageLpa,
          recruitmentDate,
          skills,
          isDemo: true,
        });
      }
    });
  });

  return records;
}

export const DEMO_PLACEMENTS = generateDemoDataset();
