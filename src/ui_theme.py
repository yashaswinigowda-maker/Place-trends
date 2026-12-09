"""Enterprise Design System (Linear / Vercel / Stripe inspired) for PlaceTrends."""

from __future__ import annotations

import html

LUCIDE_ICONS = {
    "logo": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>',
    "records": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
    "building": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4"/><path d="M8 6h.01M16 6h.01M12 6h.01M12 10h.01M12 14h.01M16 10h.01M16 14h.01M8 10h.01M8 14h.01"/></svg>',
    "layers": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    "calendar": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
    "award": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/></svg>',
    "sparkles": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>',
    "user": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>',
    "bot": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="11" width="18" height="10" rx="2"/><circle cx="12" cy="5" r="2"/><path d="M12 7v4"/><line x1="8" y1="16" x2="8" y2="16"/><line x1="16" y1="16" x2="16" y2="16"/></svg>',
}

HERO_AI_SVG = (
    '<svg viewBox="0 0 360 190" width="100%" height="175" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Four-year placement trajectory chart">'
    '<rect x="8" y="8" width="344" height="174" rx="12" fill="rgba(79,70,229,0.06)" stroke="rgba(99,102,241,0.28)"/>'
    '<line x1="36" y1="146" x2="324" y2="146" stroke="rgba(148,163,184,0.28)" stroke-width="1"/>'
    '<rect x="48" y="102" width="40" height="44" rx="4" fill="#6366F1" opacity="0.55"/>'
    '<rect x="116" y="114" width="40" height="32" rx="4" fill="#6366F1" opacity="0.45"/>'
    '<rect x="184" y="86" width="40" height="60" rx="4" fill="#4F46E5" opacity="0.80"/>'
    '<rect x="252" y="54" width="40" height="92" rx="4" fill="#4F46E5"/>'
    '<path d="M68 96 L136 108 L204 80 L272 48" stroke="#2563EB" stroke-width="2.5" stroke-linecap="round"/>'
    '<circle cx="68" cy="96" r="4" fill="#4F46E5"/><circle cx="136" cy="108" r="4" fill="#4F46E5"/>'
    '<circle cx="204" cy="80" r="4" fill="#2563EB"/><circle cx="272" cy="48" r="5" fill="#10B981"/>'
    '<text x="36" y="34" fill="currentColor" font-family="Inter,sans-serif" font-size="11" font-weight="600">4-YEAR PLACEMENT VOLUME (2022–26)</text>'
    '<text x="52" y="164" fill="#64748B" font-family="Inter,sans-serif" font-size="10">22–23</text>'
    '<text x="120" y="164" fill="#64748B" font-family="Inter,sans-serif" font-size="10">23–24</text>'
    '<text x="188" y="164" fill="#64748B" font-family="Inter,sans-serif" font-size="10">24–25</text>'
    '<text x="256" y="164" fill="#10B981" font-family="Inter,sans-serif" font-size="10">25–26*</text>'
    '</svg>'
)


def get_theme_css(dark_mode: bool) -> str:
    if dark_mode:
        vars_block = """
        --bg-canvas: #090D16;
        --bg-surface: #111827;
        --bg-elevated: #182235;
        --bg-sidebar: #0B1120;
        --border-subtle: rgba(148, 163, 184, 0.18);
        --border-strong: rgba(148, 163, 184, 0.30);
        --text-primary: #F8FAFC;
        --text-secondary: #CBD5E1;
        --text-muted: #94A3B8;
        --accent-primary: #6366F1;
        --accent-hover: #4F46E5;
        --accent-soft: rgba(99, 102, 241, 0.16);
        --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.35);
        """
    else:
        vars_block = """
        --bg-canvas: #F8FAFC;
        --bg-surface: #FFFFFF;
        --bg-elevated: #F1F5F9;
        --bg-sidebar: #0F172A;
        --border-subtle: #E2E8F0;
        --border-strong: #CBD5E1;
        --text-primary: #0F172A;
        --text-secondary: #334155;
        --text-muted: #64748B;
        --accent-primary: #4F46E5;
        --accent-hover: #4338CA;
        --accent-soft: #EEF2FF;
        --shadow-sm: 0 1px 3px rgba(15, 23, 42, 0.06);
        """

    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {{
    {vars_block}
    --success: #10B981;
    --warning: #F59E0B;
    --error: #EF4444;
    --space-1: 8px;
    --space-2: 16px;
    --space-3: 24px;
    --space-4: 32px;
    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-lg: 12px;
    --z-topbar: 20;
}}

html, body, [class*="css"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--text-primary);
}}

h1, h2, h3, h4 {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    letter-spacing: -0.02em;
    color: var(--text-primary);
}}

html, body, .stApp {{
    background: var(--bg-canvas);
    color: var(--text-primary);
    overflow-x: hidden;
    overflow-y: auto;
}}

#MainMenu, footer {{
    visibility: hidden;
}}

header[data-testid="stHeader"] {{
    background: transparent !important;
    height: 2.75rem !important;
}}

.block-container {{
    padding-top: 3rem !important;
    padding-bottom: var(--space-4) !important;
    max-width: 1400px !important;
}}

*:focus-visible {{
    outline: 2px solid var(--accent-primary) !important;
    outline-offset: 2px !important;
}}

/* Sidebar */
section[data-testid="stSidebar"] {{
    background: var(--bg-sidebar);
    border-right: 1px solid rgba(148, 163, 184, 0.14);
}}

section[data-testid="stSidebar"] > div:first-child {{
    overflow-y: auto;
    padding-top: var(--space-2);
}}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] h3 {{
    color: #E2E8F0;
}}

.pt-nav-group {{
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #64748B;
    margin: 12px 4px 4px 4px;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button {{
    display: flex !important;
    align-items: center !important;
    justify-content: flex-start !important;
    height: 36px !important;
    min-height: 36px !important;
    border-radius: var(--radius-sm) !important;
    padding: 0 12px !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    transition: background 160ms ease, color 160ms ease !important;
    margin-bottom: 2px !important;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="secondary"] {{
    background: transparent !important;
    color: #94A3B8 !important;
    border: 1px solid transparent !important;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="secondary"]:hover {{
    background: rgba(255, 255, 255, 0.06) !important;
    color: #F8FAFC !important;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] {{
    background: rgba(99, 102, 241, 0.16) !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    border: 1px solid rgba(99, 102, 241, 0.30) !important;
    box-shadow: inset 3px 0 0 #6366F1 !important;
}}

section[data-testid="stSidebar"] .st-key-clear_filters_btn button {{
    justify-content: center !important;
    background: transparent !important;
    border: 1px solid rgba(148, 163, 184, 0.28) !important;
    color: #CBD5E1 !important;
}}

section[data-testid="stSidebar"] .st-key-clear_filters_btn button:hover {{
    border-color: #6366F1 !important;
    color: #FFFFFF !important;
}}

section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
    background: #1E293B !important;
    border: 1px solid rgba(148, 163, 184, 0.24) !important;
    border-radius: var(--radius-sm) !important;
    min-height: 38px !important;
    color: #F8FAFC !important;
}}

section[data-testid="stSidebar"] span[data-baseweb="tag"] {{
    background: rgba(99, 102, 241, 0.25) !important;
    border: 1px solid rgba(99, 102, 241, 0.45) !important;
    border-radius: 999px !important;
    color: #F8FAFC !important;
}}

/* Top Bar & Headers */
.pt-topbar {{
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 8px 14px;
    height: 44px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: var(--shadow-sm);
}}

.pt-page-header {{
    border-bottom: 1px solid var(--border-subtle);
    padding-bottom: 12px;
    margin-bottom: var(--space-2);
}}

.pt-page-title {{
    font-size: 1.35rem;
    font-weight: 700;
    color: var(--text-primary);
    margin: 0;
}}

.pt-page-sub {{
    font-size: 0.875rem;
    color: var(--text-muted);
    margin: 2px 0 0 0;
}}

/* Cards */
.pt-surface {{
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: var(--space-2) var(--space-3);
    box-shadow: var(--shadow-sm);
    margin-bottom: var(--space-2);
}}

.pt-kpi {{
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: 16px;
    box-shadow: var(--shadow-sm);
    transition: border-color 160ms ease, transform 160ms ease;
    min-height: 124px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}}

.pt-kpi:hover {{
    border-color: var(--accent-primary);
    transform: translateY(-2px);
}}

.pt-kpi-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
}}

.pt-kpi-icon {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    border-radius: var(--radius-sm);
    background: var(--accent-soft);
    color: var(--accent-primary);
}}

.pt-kpi-label {{
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.04em;
}}

.pt-kpi-val {{
    font-size: 1.75rem;
    font-weight: 700;
    color: var(--text-primary);
    margin: 4px 0;
    font-variant-numeric: tabular-nums;
}}

.pt-kpi-foot {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
}}

.pt-kpi-sub {{
    font-size: 0.76rem;
    font-weight: 500;
    color: var(--text-secondary);
}}

/* Filter Bar & Chips */
.pt-filter-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    padding: 8px 0 12px 0;
    border-bottom: 1px solid var(--border-subtle);
    margin-bottom: var(--space-2);
}}

.pt-chip {{
    display: inline-block;
    background: var(--bg-elevated);
    border: 1px solid var(--border-subtle);
    color: var(--text-secondary);
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 500;
    margin-right: 6px;
}}

.pt-match-badge {{
    background: var(--accent-soft);
    color: var(--accent-primary);
    border: 1px solid rgba(99, 102, 241, 0.25);
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
}}

.pt-insight {{
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-left: 3px solid var(--accent-primary);
    border-radius: var(--radius-md);
    padding: 10px 14px;
    margin-bottom: 8px;
    color: var(--text-primary);
    font-size: 0.88rem;
}}

/* Chat */
.chat-user {{
    background: var(--accent-primary);
    color: #FFFFFF;
    padding: 10px 14px;
    border-radius: 12px 12px 2px 12px;
    margin: 6px 0;
    font-size: 0.90rem;
}}

.chat-ai {{
    background: var(--bg-surface);
    color: var(--text-primary);
    border: 1px solid var(--border-subtle);
    padding: 12px 14px;
    border-radius: 12px 12px 12px 2px;
    margin: 6px 0;
    font-size: 0.90rem;
}}

.pt-citation {{
    display: inline-block;
    background: var(--bg-elevated);
    border: 1px solid var(--border-subtle);
    color: var(--text-muted);
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 500;
    margin-top: 6px;
}}

/* Tabs & Tables */
.stTabs [data-baseweb="tab-list"] {{
    gap: 6px;
    background: var(--bg-elevated);
    padding: 4px;
    border-radius: var(--radius-md);
    border: 1px solid var(--border-subtle);
}}

.stTabs [data-baseweb="tab"] {{
    border-radius: var(--radius-sm);
    padding: 6px 14px;
    font-weight: 500;
}}

.stTabs [aria-selected="true"] {{
    background: var(--bg-surface) !important;
    color: var(--accent-primary) !important;
    box-shadow: var(--shadow-sm);
}}

div[data-testid="stDataFrame"] {{
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    overflow: auto;
}}

@media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{
        transition: none !important;
        animation: none !important;
    }}
}}

@media (max-width: 1024px) {{
    .block-container {{
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }}
    .pt-kpi-val {{
        font-size: 1.45rem !important;
    }}
}}
</style>
"""


def build_sparkline_svg(values: list[int | float], stroke: str = "#4F46E5") -> str:
    """Render a crisp 64x20 inline SVG sparkline from real historical values."""
    if not values or len(values) < 2:
        return ""
    w, h, pad = 64, 20, 3
    vmin, vmax = min(values), max(values)
    span = (vmax - vmin) if vmax != vmin else 1.0
    pts = []
    for i, v in enumerate(values):
        x = pad + (i / (len(values) - 1)) * (w - 2 * pad)
        y = (h - pad) - ((v - vmin) / span) * (h - 2 * pad)
        pts.append(f"{x:.1f},{y:.1f}")
    return (
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" aria-hidden="true">'
        f'<polyline points="{" ".join(pts)}" stroke="{stroke}" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round"/></svg>'
    )


def render_kpi_card(
    col,
    icon_key: str,
    accent: str,
    label: str,
    value: str | int,
    sub: str,
    spark_values: list[int | float] | None = None,
) -> None:
    icon_svg = LUCIDE_ICONS.get(icon_key, LUCIDE_ICONS["sparkles"])
    spark_html = build_sparkline_svg(spark_values, stroke=accent) if spark_values else ""
    safe_label = html.escape(str(label))
    safe_val = html.escape(str(value))
    safe_sub = html.escape(str(sub))
    card_html = (
        f'<div class="pt-kpi">'
        f'<div class="pt-kpi-head"><span class="pt-kpi-label">{safe_label}</span>'
        f'<span class="pt-kpi-icon">{icon_svg}</span></div>'
        f'<div class="pt-kpi-val">{safe_val}</div>'
        f'<div class="pt-kpi-foot"><span class="pt-kpi-sub">{safe_sub}</span>{spark_html}</div>'
        f'</div>'
    )
    col.markdown(card_html, unsafe_allow_html=True)
