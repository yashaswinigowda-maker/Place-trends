# PlaceTrends – React + Vite Placement Intelligence Frontend

Enterprise placement intelligence dashboard built with **React 19**, **Vite**, **Tailwind CSS**, **Recharts**, **Lucide React**, **React Router**, **Framer Motion**, and **SheetJS (`xlsx`)**.

## Setup & Local Development

```bash
cd frontend
npm install
npm run dev
```

## Production Build

```bash
npm run build
```

## Architecture

- `src/data/demoPlacements.js` — Anonymized 4-year (2022–2025) **DEMO DATA** generator (API-ready schema).
- `src/services/placementService.js` — Deterministic aggregations for KPIs, YoY trends, departments, companies, salary bands, outcomes, skills, and Excel export.
- `src/context/PlacementContext.jsx` — Shared global state for year, department, search, and theme.
- `src/layouts/DashboardLayout.jsx` — Collapsible dark-navy sidebar, mobile drawer, and topbar.
- `src/pages/*` — All 10 interactive dashboard pages.
