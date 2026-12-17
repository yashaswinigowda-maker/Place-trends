"""Slate & Indigo Enterprise Design System for PlaceTrends."""

from __future__ import annotations

import html

CHART_PALETTE = ["#8B5CF6", "#3B82F6", "#06B6D4", "#EC4899", "#14B8A6", "#10B981", "#FBBF24", "#F97316"]

BRANCH_COLOR_MAP = {
    "CSE": "#4F46E5",
    "CSE-AI": "#6366F1",
    "ISE": "#0EA5E9",
    "IT": "#0EA5E9",
    "ECE": "#14B8A6",
    "EEE": "#F59E0B",
    "MECH": "#64748B",
    "CIVIL": "#8B5CF6",
    "MBA": "#3B82F6",
    "MCA": "#06B6D4",
    "AI": "#10B981",
    "DS": "#EC4899",
    "CSBS": "#94A3B8",
    "BCA": "#475569",
    "Unknown": "#CBD5E1",
}

LUCIDE_ICONS = {
    "logo": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>',
    "records": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
    "building": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4"/><path d="M8 6h.01M16 6h.01M12 6h.01M12 10h.01M12 14h.01M16 10h.01M16 14h.01M8 10h.01M8 14h.01"/></svg>',
    "layers": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    "calendar": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
    "award": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/></svg>',
    "sparkles": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>',
    "arrow_up": '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m18 15-6-6-6 6"/></svg>',
    "arrow_down": '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>',
}

HERO_AI_SVG = (
    '<svg viewBox="0 0 360 180" width="100%" height="165" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Four-year placement trajectory chart">'
    '<rect x="8" y="8" width="344" height="164" rx="12" fill="var(--primary-soft)" stroke="var(--border)"/>'
    '<line x1="36" y1="138" x2="324" y2="138" stroke="var(--border)" stroke-width="1"/>'
    '<rect x="48" y="96" width="40" height="42" rx="4" fill="#4F46E5" opacity="0.55"/>'
    '<rect x="116" y="108" width="40" height="30" rx="4" fill="#4F46E5" opacity="0.45"/>'
    '<rect x="184" y="80" width="40" height="58" rx="4" fill="#0EA5E9" opacity="0.80"/>'
    '<rect x="252" y="50" width="40" height="88" rx="4" fill="#14B8A6"/>'
    '<path d="M68 90 L136 102 L204 74 L272 44" stroke="#4F46E5" stroke-width="2.5" stroke-linecap="round"/>'
    '<circle cx="68" cy="90" r="4" fill="#4F46E5"/><circle cx="136" cy="102" r="4" fill="#4F46E5"/>'
    '<circle cx="204" cy="74" r="4" fill="#0EA5E9"/><circle cx="272" cy="44" r="5" fill="#14B8A6"/>'
    '<text x="36" y="32" fill="var(--text)" font-family="Inter,sans-serif" font-size="11" font-weight="600">4-YEAR PLACEMENT TRAJECTORY</text>'
    '<text x="52" y="156" fill="var(--text-muted)" font-family="Inter,sans-serif" font-size="10">22–23</text>'
    '<text x="120" y="156" fill="var(--text-muted)" font-family="Inter,sans-serif" font-size="10">23–24</text>'
    '<text x="188" y="156" fill="var(--text-muted)" font-family="Inter,sans-serif" font-size="10">24–25</text>'
    '<text x="256" y="156" fill="#14B8A6" font-family="Inter,sans-serif" font-size="10">25–26*</text>'
    '</svg>'
)


def get_theme_css(dark_mode: bool) -> str:
    if dark_mode:
        vars_block = """
        --bg: #0A0E1A;
        --surface: #121829;
        --surface-2: #1A2136;
        --border: #263049;
        --text: #E8ECF6;
        --text-muted: #94A0BC;
        --primary: #818CF8;
        --primary-hover: #6366F1;
        --primary-soft: rgba(129, 140, 248, 0.14);
        --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.35);
        """
    else:
        vars_block = """
        --bg: #F6F7FB;
        --surface: #FFFFFF;
        --surface-2: #F1F3F9;
        --border: #E3E6EF;
        --text: #0F172A;
        --text-muted: #5B6478;
        --primary: #4F46E5;
        --primary-hover: #4338CA;
        --primary-soft: #EEF0FF;
        --shadow-sm: 0 1px 3px rgba(15, 23, 42, 0.06);
        """

    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {{
    {vars_block}
    --sidebar-bg: #0B1020;
    --sidebar-text: #AEB6CC;
    --success: #16A34A;
    --warning: #D97706;
    --danger: #DC2626;
    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-lg: 12px;
    --fs-12: 12px;
    --fs-14: 14px;
    --fs-16: 16px;
    --fs-20: 20px;
    --fs-28: 28px;
    --fs-36: 36px;
}}

html, body, [class*="css"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    font-size: var(--fs-14);
    color: var(--text);
}}

h1, h2, h3, h4 {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    letter-spacing: -0.02em;
    color: var(--text);
}}

html, body, .stApp {{
    background: var(--bg);
    color: var(--text);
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
    padding-bottom: 32px !important;
    max-width: 1400px !important;
}}

*:focus-visible {{
    outline: 2px solid var(--primary) !important;
    outline-offset: 2px !important;
}}

/* Primary buttons use --primary, never Streamlit red */
button[kind="primary"] {{
    background-color: var(--primary) !important;
    border-color: var(--primary) !important;
    color: #FFFFFF !important;
}}
button[kind="primary"]:hover {{
    background-color: var(--primary-hover) !important;
    border-color: var(--primary-hover) !important;
}}

/* Sidebar */
section[data-testid="stSidebar"] {{
    background: var(--sidebar-bg);
    border-right: 1px solid rgba(174, 182, 204, 0.14);
}}

section[data-testid="stSidebar"] > div:first-child {{
    overflow-y: auto;
    padding-top: 16px;
}}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] h3 {{
    color: var(--sidebar-text);
}}

.pt-nav-group {{
    font-size: 11px;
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
    font-size: var(--fs-14) !important;
    font-weight: 500 !important;
    transition: background 160ms ease, color 160ms ease !important;
    margin-bottom: 2px !important;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="secondary"] {{
    background: transparent !important;
    color: var(--sidebar-text) !important;
    border: 1px solid transparent !important;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="secondary"]:hover {{
    background: rgba(255, 255, 255, 0.06) !important;
    color: #FFFFFF !important;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] {{
    background: var(--primary-soft) !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    border: 1px solid rgba(129, 140, 248, 0.30) !important;
    box-shadow: inset 3px 0 0 var(--primary) !important;
}}

section[data-testid="stSidebar"] .st-key-clear_filters_btn button {{
    justify-content: center !important;
    background: transparent !important;
    border: 1px solid rgba(174, 182, 204, 0.28) !important;
    color: var(--sidebar-text) !important;
}}

section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
    background: #141B2D !important;
    border: 1px solid #263049 !important;
    border-radius: var(--radius-sm) !important;
    min-height: 38px !important;
    color: #E8ECF6 !important;
}}

section[data-testid="stSidebar"] span[data-baseweb="tag"] {{
    background: var(--primary-soft) !important;
    border: 1px solid var(--primary) !important;
    border-radius: 999px !important;
    color: #FFFFFF !important;
}}

/* Top Bar & Page Headers */
.pt-topbar {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 8px 14px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: var(--shadow-sm);
}}

.pt-page-header {{
    border-bottom: 1px solid var(--border);
    padding-bottom: 12px;
    margin-bottom: 16px;
}}

.pt-page-title {{
    font-size: var(--fs-20);
    font-weight: 700;
    color: var(--text);
    margin: 0;
}}

.pt-page-sub {{
    font-size: var(--fs-14);
    color: var(--text-muted);
    margin: 2px 0 0 0;
}}

.pt-surface {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 16px 20px;
    box-shadow: var(--shadow-sm);
    margin-bottom: 16px;
}}

.pt-kpi {{
    background: var(--surface);
    border: 1px solid var(--border);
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
    border-color: var(--primary);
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
    background: var(--primary-soft);
    color: var(--primary);
}}

.pt-kpi-label {{
    font-size: var(--fs-12);
    font-weight: 600;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.04em;
}}

.pt-kpi-val {{
    font-size: var(--fs-28);
    font-weight: 700;
    color: var(--text);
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
    font-size: var(--fs-12);
    font-weight: 500;
    color: var(--text-muted);
}}

.pt-delta-up {{
    display: inline-flex;
    align-items: center;
    gap: 2px;
    font-size: var(--fs-12);
    font-weight: 600;
    color: var(--success);
}}

.pt-delta-down {{
    display: inline-flex;
    align-items: center;
    gap: 2px;
    font-size: var(--fs-12);
    font-weight: 600;
    color: var(--danger);
}}

.pt-filter-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    padding: 8px 0 12px 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 16px;
}}

.pt-chip {{
    display: inline-block;
    background: var(--surface-2);
    border: 1px solid var(--border);
    color: var(--text-muted);
    padding: 2px 10px;
    border-radius: 999px;
    font-size: var(--fs-12);
    font-weight: 500;
    margin-right: 6px;
}}

.pt-match-badge {{
    background: var(--primary-soft);
    color: var(--primary);
    border: 1px solid var(--border);
    padding: 3px 10px;
    border-radius: 999px;
    font-size: var(--fs-12);
    font-weight: 600;
    font-variant-numeric: tabular-nums;
}}

.pt-insight {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--primary);
    border-radius: var(--radius-md);
    padding: 10px 14px;
    margin-bottom: 8px;
    color: var(--text);
    font-size: var(--fs-14);
}}

.chat-user {{
    background: var(--primary);
    color: #FFFFFF;
    padding: 10px 14px;
    border-radius: 12px 12px 2px 12px;
    margin: 6px 0;
    font-size: var(--fs-14);
}}

.chat-ai {{
    background: var(--surface);
    color: var(--text);
    border: 1px solid var(--border);
    padding: 12px 14px;
    border-radius: 12px 12px 12px 2px;
    margin: 6px 0;
    font-size: var(--fs-14);
}}

.pt-citation {{
    display: inline-block;
    background: var(--surface-2);
    border: 1px solid var(--border);
    color: var(--text-muted);
    padding: 2px 8px;
    border-radius: 999px;
    font-size: var(--fs-12);
    font-weight: 500;
    margin-top: 6px;
}}

.stTabs [data-baseweb="tab-list"] {{
    gap: 6px;
    background: var(--surface-2);
    padding: 4px;
    border-radius: var(--radius-md);
    border: 1px solid var(--border);
}}

.stTabs [data-baseweb="tab"] {{
    border-radius: var(--radius-sm);
    padding: 6px 14px;
    font-weight: 500;
}}

.stTabs [aria-selected="true"] {{
    background: var(--surface) !important;
    color: var(--primary) !important;
    box-shadow: var(--shadow-sm);
}}

div[data-testid="stDataFrame"] {{
    border: 1px solid var(--border);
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
        font-size: 22px !important;
    }}
}}
/* Futuristic Midnight Navy & Violet/Cyan Glassmorphism Theme */
[data-testid="stSidebar"] {{ display: none !important; }}
[data-testid="stAppViewContainer"], [data-testid="stMain"], section.main, .stApp {{
  background: {"radial-gradient(circle at 15% 15%, rgba(139, 92, 246, 0.28), transparent 38%), radial-gradient(circle at 85% 20%, rgba(56, 189, 248, 0.20), transparent 35%), linear-gradient(135deg, #070B1E 0%, #0E1333 50%, #15123B 100%)" if dark_mode else "#F1F5F9"} !important;
  color: {"#F8FAFC" if dark_mode else "#0F172A"} !important;
}}
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp span, .stApp label, .stApp li {{
  color: {"#F8FAFC" if dark_mode else "#0F172A"};
}}
.pt-page-head, .pt-kpi, .pt-insight, [data-testid="stMetric"], div[data-testid="stVerticalBlockBorderWrapper"] {{
  background: {"rgba(17, 22, 56, 0.78)" if dark_mode else "#FFFFFF"} !important;
  backdrop-filter: blur(14px);
  border: 1px solid {"rgba(139, 92, 246, 0.38)" if dark_mode else "#E2E8F0"} !important;
  border-radius: 16px !important;
  box-shadow: {"0 10px 32px rgba(4, 6, 20, 0.55)" if dark_mode else "0 4px 16px rgba(15, 23, 42, 0.06)"} !important;
}}
.pt-kpi:hover, .pt-insight:hover {{
  border-color: {"#38BDF8" if dark_mode else "#2563EB"} !important;
  transform: translateY(-2px);
  transition: all 0.2s ease;
}}
.pt-kpi-label, .pt-kpi-sub, .stCaption, small {{ color: {"#CBD5E1" if dark_mode else "#475569"} !important; }}
.pt-kpi-val {{ color: {"#FFFFFF" if dark_mode else "#0F172A"} !important; }}
.stButton > button[kind="primary"] {{
  background: linear-gradient(135deg, #8B5CF6, #EC4899) !important;
  color: #FFFFFF !important;
  border: none !important;
  border-radius: 999px !important;
  font-weight: 600 !important;
}}
.stButton > button[kind="secondary"] {{
  background: {"rgba(24, 31, 74, 0.85)" if dark_mode else "#FFFFFF"} !important;
  color: {"#E2E8F0" if dark_mode else "#0F172A"} !important;
  border: 1px solid {"rgba(139, 92, 246, 0.35)" if dark_mode else "#E2E8F0"} !important;
  border-radius: 999px !important;
}}
</style>
"""


def build_sparkline_svg(values: list[int | float], stroke: str = "var(--primary)") -> str:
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
    delta_pct: float | None = None,
) -> None:
    icon_svg = LUCIDE_ICONS.get(icon_key, LUCIDE_ICONS["sparkles"])
    spark_html = build_sparkline_svg(spark_values, stroke=accent) if spark_values else ""
    delta_html = ""
    if delta_pct is not None:
        cls = "pt-delta-up" if delta_pct >= 0 else "pt-delta-down"
        arrow = LUCIDE_ICONS["arrow_up"] if delta_pct >= 0 else LUCIDE_ICONS["arrow_down"]
        delta_html = f'<span class="{cls}">{arrow}{delta_pct:+.1f}%</span>'

    safe_label = html.escape(str(label))
    safe_val = html.escape(str(value))
    safe_sub = html.escape(str(sub))
    card_html = (
        f'<div class="pt-kpi">'
        f'<div class="pt-kpi-head"><span class="pt-kpi-label">{safe_label}</span>'
        f'<span class="pt-kpi-icon">{icon_svg}</span></div>'
        f'<div class="pt-kpi-val">{safe_val}</div>'
        f'<div class="pt-kpi-foot"><span class="pt-kpi-sub">{safe_sub}</span>{delta_html}{spark_html}</div>'
        f'</div>'
    )
    col.markdown(card_html, unsafe_allow_html=True)
