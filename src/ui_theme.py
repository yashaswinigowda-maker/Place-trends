"""VibeFinder-inspired Dark Cinematic Enterprise Design System for PlaceTrends."""

from __future__ import annotations

import html

LUCIDE_ICONS = {
    "logo": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>',
    "records": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
    "building": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2" ry="2"/><path d="M9 22v-4h6v4"/><path d="M8 6h.01"/><path d="M16 6h.01"/><path d="M12 6h.01"/><path d="M12 10h.01"/><path d="M12 14h.01"/><path d="M16 10h.01"/><path d="M16 14h.01"/><path d="M8 10h.01"/><path d="M8 14h.01"/></svg>',
    "layers": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    "calendar": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
    "award": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/></svg>',
    "sparkles": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>',
}

HERO_AI_SVG = (
    '<svg viewBox="0 0 360 220" width="100%" height="200" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<defs><linearGradient id="g1" x1="0" y1="0" x2="360" y2="220" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#7655FF"/><stop offset="55%" stop-color="#35D5E8"/><stop offset="100%" stop-color="#F2B84B"/>'
    '</linearGradient></defs>'
    '<rect x="12" y="14" width="336" height="192" rx="18" fill="rgba(17,26,48,0.85)" stroke="rgba(161,123,255,0.35)"/>'
    '<circle cx="280" cy="64" r="46" fill="rgba(118,85,255,0.16)" stroke="rgba(161,123,255,0.35)" stroke-dasharray="4 4"/>'
    '<circle cx="280" cy="64" r="24" fill="rgba(53,213,232,0.16)" stroke="#35D5E8"/>'
    '<rect x="34" y="130" width="36" height="52" rx="6" fill="#7655FF" opacity="0.85"/>'
    '<rect x="82" y="112" width="36" height="70" rx="6" fill="#A17BFF" opacity="0.85"/>'
    '<rect x="130" y="92" width="36" height="90" rx="6" fill="#35D5E8" opacity="0.90"/>'
    '<rect x="178" y="68" width="36" height="114" rx="6" fill="#F2B84B" opacity="0.92"/>'
    '<path d="M52 116 L100 98 L148 78 L196 52 L280 64" stroke="url(#g1)" stroke-width="3" stroke-linecap="round"/>'
    '<circle cx="52" cy="116" r="5" fill="#FFFFFF"/><circle cx="100" cy="98" r="5" fill="#FFFFFF"/>'
    '<circle cx="148" cy="78" r="5" fill="#35D5E8"/><circle cx="196" cy="52" r="6" fill="#F2B84B"/>'
    '<circle cx="280" cy="64" r="6" fill="#35D5E8"/>'
    '<text x="34" y="44" fill="#E6E8F0" font-family="Inter,sans-serif" font-size="12" font-weight="700">4-YEAR PLACEMENT TRAJECTORY</text>'
    '<text x="34" y="62" fill="#A3AAC0" font-family="Inter,sans-serif" font-size="10">2022–23 · 2023–24 · 2024–25 · 2025–26</text>'
    '</svg>'
)


def get_theme_css(dark_mode: bool) -> str:
    if dark_mode:
        bg = "radial-gradient(circle at 12% 10%, #211747 0%, #111A30 42%, #0B1020 100%)"
        surface = "rgba(17, 26, 48, 0.86)"
        surface_solid = "#111A30"
        border = "rgba(121, 87, 255, 0.25)"
        text_primary = "#FFFFFF"
        text_muted = "#A3AAC0"
        shadow = "0 12px 32px rgba(0, 0, 0, 0.45)"
        chip_bg = "rgba(121, 87, 255, 0.20)"
        chip_text = "#E6E8F0"
        chat_ai_bg = "rgba(23, 22, 47, 0.94)"
    else:
        bg = "linear-gradient(145deg, #F7F8FC 0%, #F3F0FF 52%, #ECFEFF 100%)"
        surface = "rgba(255, 255, 255, 0.94)"
        surface_solid = "#FFFFFF"
        border = "rgba(118, 85, 255, 0.16)"
        text_primary = "#0B1020"
        text_muted = "#475569"
        shadow = "0 8px 24px rgba(11, 16, 32, 0.06)"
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

html, body, .stApp {{
    background: {bg};
    color: {text_primary};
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
    padding-top: 3.1rem !important;
    padding-bottom: 2rem !important;
    max-width: 1440px !important;
}}

section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #10172B 0%, #141B38 60%, #1B1842 100%);
    border-right: 1px solid rgba(121, 87, 255, 0.24);
}}

section[data-testid="stSidebar"] > div:first-child {{
    overflow-y: auto;
    padding-top: 1rem;
}}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] h3 {{
    color: #E6E8F0;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button {{
    display: flex !important;
    align-items: center !important;
    justify-content: flex-start !important;
    height: 40px !important;
    min-height: 40px !important;
    border-radius: 10px !important;
    padding: 0 0.85rem !important;
    font-size: 0.86rem !important;
    font-weight: 600 !important;
    transition: all 0.18s ease !important;
    margin-bottom: 2px !important;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="secondary"] {{
    background: transparent !important;
    color: #A3AAC0 !important;
    border: 1px solid transparent !important;
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="secondary"]:hover {{
    background: rgba(121, 87, 255, 0.16) !important;
    color: #FFFFFF !important;
    transform: translateX(3px);
}}

section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] {{
    background: linear-gradient(135deg, #7957FF 0%, #9B72FF 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(50, 213, 240, 0.45) !important;
    box-shadow: 0 6px 18px rgba(121, 87, 255, 0.35), inset 3px 0 0 #32D5F0 !important;
}}

section[data-testid="stSidebar"] .st-key-clear_filters_btn button {{
    justify-content: center !important;
    background: rgba(50, 213, 240, 0.12) !important;
    border: 1px solid rgba(50, 213, 240, 0.40) !important;
    color: #32D5F0 !important;
    font-weight: 700 !important;
}}

section[data-testid="stSidebar"] .st-key-clear_filters_btn button:hover {{
    background: rgba(50, 213, 240, 0.22) !important;
    transform: none !important;
}}

section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
    background: #171F3D !important;
    border: 1px solid rgba(121, 87, 255, 0.32) !important;
    border-radius: 10px !important;
    min-height: 40px !important;
    color: #FFFFFF !important;
}}

section[data-testid="stSidebar"] div[data-baseweb="select"] > div:hover,
section[data-testid="stSidebar"] div[data-baseweb="select"] > div:focus-within {{
    border-color: #7957FF !important;
    box-shadow: 0 0 0 2px rgba(121, 87, 255, 0.24) !important;
}}

section[data-testid="stSidebar"] span[data-baseweb="tag"] {{
    background: rgba(121, 87, 255, 0.30) !important;
    border: 1px solid rgba(155, 114, 255, 0.50) !important;
    border-radius: 999px !important;
    color: #FFFFFF !important;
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
    background: linear-gradient(135deg, #7655FF, #9B72FF) !important;
    color: #FFFFFF !important;
}}

div[data-testid="stDataFrame"] {{
    border: 1px solid {border};
    border-radius: 12px;
    overflow: auto;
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

@keyframes fadeSlideUp {{
    from {{ opacity: 0; transform: translateY(8px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}

.pt-topbar {{
    background: {surface};
    backdrop-filter: blur(12px);
    border: 1px solid {border};
    border-radius: 14px;
    padding: 0.55rem 0.95rem;
    box-shadow: {shadow};
}}

.pt-hero {{
    background: linear-gradient(135deg, #0B1020 0%, #17162F 48%, #211747 100%);
    border: 1px solid rgba(121, 87, 255, 0.35);
    color: #FFFFFF;
    padding: 1.5rem 1.75rem;
    border-radius: 20px;
    box-shadow: 0 20px 44px rgba(11, 16, 32, 0.55);
    margin-bottom: 0.95rem;
    animation: fadeSlideUp 0.30s ease-out both;
}}

.pt-badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(50, 213, 240, 0.14);
    color: #32D5F0;
    border: 1px solid rgba(50, 213, 240, 0.35);
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    margin-bottom: 0.65rem;
}}

.pt-kpi {{
    background: {surface};
    backdrop-filter: blur(12px);
    border: 1px solid {border};
    border-radius: 16px;
    padding: 1rem 1.1rem;
    box-shadow: {shadow};
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    animation: fadeSlideUp 0.35s ease-out both;
    min-height: 132px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}}

.pt-kpi:hover {{
    transform: translateY(-3px);
    box-shadow: 0 14px 30px rgba(121, 87, 255, 0.22);
    border-color: #9B72FF;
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
    font-size: 0.73rem;
    font-weight: 700;
    color: {text_muted};
    text-transform: uppercase;
    letter-spacing: 0.04em;
}}

.pt-kpi-val {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.8rem;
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
    color: #32D5F0;
}}

.pt-glass-card {{
    background: {surface};
    backdrop-filter: blur(12px);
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
    border-left: 4px solid #32D5F0;
    border-radius: 10px;
    padding: 0.8rem 1rem;
    margin-bottom: 0.5rem;
    box-shadow: {shadow};
    color: {text_primary};
    font-size: 0.90rem;
}}

.chat-user {{
    background: linear-gradient(135deg, #7655FF 0%, #9B72FF 100%);
    color: #FFFFFF;
    padding: 0.85rem 1.1rem;
    border-radius: 16px 16px 4px 16px;
    margin: 0.45rem 0;
    box-shadow: 0 6px 16px rgba(118, 85, 255, 0.28);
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


def build_sparkline_svg(values: list[int | float], stroke: str = "#32D5F0") -> str:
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
