"""Enterprise SaaS design system (Linear/Stripe/Vercel inspired) for PlaceTrends."""

from __future__ import annotations

LUCIDE_ICONS = {
    "logo": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>',
    "records": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
    "building": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2" ry="2"/><path d="M9 22v-4h6v4"/><path d="M8 6h.01"/><path d="M16 6h.01"/><path d="M12 6h.01"/><path d="M12 10h.01"/><path d="M12 14h.01"/><path d="M16 10h.01"/><path d="M16 14h.01"/><path d="M8 10h.01"/><path d="M8 14h.01"/></svg>',
    "layers": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    "calendar": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
    "award": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/></svg>',
    "sparkles": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>',
}


def get_theme_css(dark_mode: bool) -> str:
    if dark_mode:
        bg = "radial-gradient(circle at top left, #17203B 0%, #10172A 48%, #090D18 100%)"
        surface = "rgba(22, 31, 53, 0.88)"
        surface_solid = "#161F35"
        border = "rgba(148, 163, 184, 0.22)"
        text_primary = "#F8FAFC"
        text_muted = "#94A3B8"
        shadow = "0 10px 30px rgba(0, 0, 0, 0.35)"
        chip_bg = "rgba(124, 58, 237, 0.22)"
        chip_text = "#DDD6FE"
        chat_ai_bg = "rgba(22, 31, 53, 0.94)"
    else:
        bg = "linear-gradient(145deg, #F7F8FC 0%, #F3F0FF 52%, #ECFEFF 100%)"
        surface = "rgba(255, 255, 255, 0.92)"
        surface_solid = "#FFFFFF"
        border = "rgba(67, 56, 202, 0.14)"
        text_primary = "#10172A"
        text_muted = "#475569"
        shadow = "0 8px 24px rgba(16, 23, 42, 0.05)"
        chip_bg = "#F3F0FF"
        chip_text = "#4338CA"
        chat_ai_bg = "#FFFFFF"

    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: {text_primary};
}}

h1, h2, h3, .jakarta {{
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
    letter-spacing: -0.02em;
}}

.stApp {{
    background: {bg};
    color: {text_primary};
}}

#MainMenu, footer {{
    visibility: hidden;
}}

header[data-testid="stHeader"] {{
    height: 0 !important;
    min-height: 0 !important;
    overflow: visible !important;
    background: transparent !important;
}}

header[data-testid="stHeader"] [data-testid="stAppDeployButton"],
header[data-testid="stHeader"] [data-testid="stMainMenu"] {{
    display: none !important;
}}

header[data-testid="stHeader"] button[data-testid="stExpandSidebarButton"] {{
    position: fixed !important;
    top: 0.5rem !important;
    right: 0.5rem !important;
    z-index: 1001 !important;
}}

body:has(header[data-testid="stHeader"] button[data-testid="stExpandSidebarButton"]) .pt-topbar {{
    padding-right: 3.5rem !important;
}}

.block-container {{
    padding: 0 1.5rem 1.5rem !important;
    max-width: 1440px !important;
}}

.block-container > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:first-child:has(style) {{
    display: none !important;
}}

@media (max-width: 1100px) {{
    .block-container {{
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }}

    div[data-testid="stHorizontalBlock"] {{
        flex-wrap: wrap;
    }}

    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
        flex: 1 1 calc(50% - 0.5rem) !important;
        min-width: 0;
    }}

    div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"] .pt-topbar) > div[data-testid="stColumn"] {{
        flex: 1 1 calc(25% - 0.75rem) !important;
    }}

    div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"] .pt-topbar) > div[data-testid="stColumn"]:first-child {{
        flex-basis: calc(45% - 0.5rem) !important;
    }}

    div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"] .pt-topbar) > div[data-testid="stColumn"]:nth-child(2) {{
        flex-basis: calc(55% - 0.5rem) !important;
    }}

    div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"] .pt-overview-metric) > div[data-testid="stColumn"] {{
        flex: 1 1 calc(30% - 0.75rem) !important;
    }}

    div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"] .pt-overview-metric) > div[data-testid="stColumn"]:last-child {{
        flex-basis: calc(40% - 0.75rem) !important;
    }}
}}

@media (max-width: 768px) {{
    .block-container {{
        padding-right: 0.75rem !important;
        padding-left: 0.75rem !important;
    }}

    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
        flex-basis: 100% !important;
    }}

    div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"] .pt-overview-metric) > div[data-testid="stColumn"] {{
        flex-basis: 100% !important;
    }}
}}

.stTabs [data-baseweb="tab-list"] {{
    gap: 8px;
    background: {surface};
    padding: 4px;
    border-radius: 12px;
    border: 1px solid {border};
}}

.stTabs [data-baseweb="tab"] {{
    border-radius: 8px;
    padding: 6px 14px;
    font-weight: 600;
}}

.stTabs [aria-selected="true"] {{
    background: linear-gradient(135deg, #4338CA, #7C3AED) !important;
    color: #FFFFFF !important;
}}

div[data-testid="stDataFrame"] {{
    border: 1px solid {border};
    border-radius: 12px;
    overflow: hidden;
}}

section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #10172A 0%, #17203B 60%, #1E1B4B 100%);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}}

section[data-testid="stSidebar"] * {{
    color: #E2E8F0 !important;
}}

section[data-testid="stSidebar"] .stRadio > div > label {{
    border-radius: 10px;
    padding: 0.42rem 0.65rem;
    margin-bottom: 0.18rem;
    transition: background 0.18s ease, transform 0.15s ease;
}}

section[data-testid="stSidebar"] .stRadio > div > label:hover {{
    background: rgba(67, 56, 202, 0.30);
    transform: translateX(3px);
}}

@keyframes fadeSlideUp {{
    from {{ opacity: 0; transform: translateY(8px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}

.pt-topbar {{
    background: {surface};
    backdrop-filter: blur(12px);
    border: 1px solid {border};
    border-radius: 14px;
    padding: 0.75rem 1.1rem;
    box-shadow: {shadow};
    margin-bottom: 0.85rem;
}}

.pt-hero {{
    background: linear-gradient(135deg, #10172A 0%, #4338CA 55%, #7C3AED 100%);
    color: #FFFFFF;
    padding: 1.85rem 2.1rem;
    border-radius: 18px;
    box-shadow: 0 16px 38px rgba(67, 56, 202, 0.22);
    margin-bottom: 1.15rem;
    animation: fadeSlideUp 0.32s ease-out both;
}}

.pt-badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(6, 182, 212, 0.20);
    color: #A5F3FC;
    border: 1px solid rgba(165, 243, 252, 0.35);
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    margin-bottom: 0.65rem;
}}

.pt-kpi {{
    background: {surface};
    backdrop-filter: blur(10px);
    border: 1px solid {border};
    border-radius: 16px;
    padding: 1.05rem 1.15rem;
    box-shadow: {shadow};
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    animation: fadeSlideUp 0.36s ease-out both;
    height: 100%;
}}

.pt-kpi:hover {{
    transform: translateY(-3px);
    box-shadow: 0 14px 28px rgba(67, 56, 202, 0.14);
    border-color: #7C3AED;
}}

.pt-kpi-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.35rem;
}}

.pt-kpi-icon {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 30px;
    height: 30px;
    border-radius: 8px;
    color: #FFFFFF;
}}

.pt-kpi-label {{
    font-size: 0.74rem;
    font-weight: 700;
    color: {text_muted};
    text-transform: uppercase;
    letter-spacing: 0.04em;
}}

.pt-kpi-val {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.85rem;
    font-weight: 800;
    color: {text_primary};
    margin: 0.15rem 0;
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
    font-weight: 600;
    color: #10B981;
}}

.pt-glass-card {{
    background: {surface};
    backdrop-filter: blur(10px);
    border: 1px solid {border};
    border-radius: 16px;
    padding: 1.1rem 1.25rem;
    box-shadow: {shadow};
    margin-bottom: 0.85rem;
}}

.pt-chip {{
    display: inline-block;
    background: {chip_bg};
    color: {chip_text};
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-right: 6px;
    margin-bottom: 4px;
}}

.pt-insight {{
    background: {surface_solid};
    border-left: 4px solid #10B981;
    border-radius: 10px;
    padding: 0.8rem 1rem;
    margin-bottom: 0.5rem;
    box-shadow: {shadow};
    color: {text_primary};
    font-size: 0.90rem;
}}

.chat-user {{
    background: linear-gradient(135deg, #4338CA 0%, #7C3AED 100%);
    color: #FFFFFF;
    padding: 0.85rem 1.1rem;
    border-radius: 16px 16px 4px 16px;
    margin: 0.45rem 0;
    box-shadow: 0 6px 16px rgba(67, 56, 202, 0.22);
}}

.chat-ai {{
    background: {chat_ai_bg};
    color: {text_primary};
    border: 1px solid {border};
    padding: 0.95rem 1.15rem;
    border-radius: 16px 16px 16px 4px;
    margin: 0.45rem 0;
    box-shadow: {shadow};
}}
</style>
"""


def build_sparkline_svg(values: list[int | float], stroke: str = "#2563EB") -> str:
    """Render a crisp 68x22 inline SVG sparkline from real historical values."""
    if not values or len(values) < 2:
        return ""
    w, h, pad = 68, 22, 3
    vmin, vmax = min(values), max(values)
    span = (vmax - vmin) if vmax != vmin else 1.0
    pts = []
    for i, v in enumerate(values):
        x = pad + (i / (len(values) - 1)) * (w - 2 * pad)
        y = (h - pad) - ((v - vmin) / span) * (h - 2 * pad)
        pts.append(f"{x:.1f},{y:.1f}")
    return (
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">'
        f'<polyline points="{" ".join(pts)}" stroke="{stroke}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round"/></svg>'
    )


import html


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
        f'<span class="pt-kpi-icon" style="background:{accent};">{icon_svg}</span></div>'
        f'<div class="pt-kpi-val">{safe_val}</div>'
        f'<div class="pt-kpi-foot"><span class="pt-kpi-sub">{safe_sub}</span>{spark_html}</div>'
        f'</div>'
    )
    col.markdown(card_html, unsafe_allow_html=True)
