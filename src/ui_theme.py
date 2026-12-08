"""Reusable SaaS styling, light/dark theme CSS, and card components for PlaceTrends."""

from __future__ import annotations

import streamlit as st


def get_theme_css(dark_mode: bool) -> str:
    if dark_mode:
        bg = "linear-gradient(135deg, #060B19 0%, #0F172A 55%, #111827 100%)"
        surface = "rgba(15, 23, 42, 0.86)"
        surface_solid = "#0F172A"
        border = "rgba(148, 163, 184, 0.20)"
        text_primary = "#F8FAFC"
        text_muted = "#94A3B8"
        shadow = "0 8px 28px rgba(0, 0, 0, 0.35)"
        chip_bg = "rgba(37, 99, 235, 0.22)"
        chip_text = "#93C5FD"
        chat_ai_bg = "rgba(30, 41, 59, 0.92)"
        chat_user_bg = "linear-gradient(135deg, #1D4ED8 0%, #6D28D9 100%)"
    else:
        bg = "linear-gradient(135deg, #F5F7FF 0%, #EEF2FF 52%, #F0FDFA 100%)"
        surface = "rgba(255, 255, 255, 0.88)"
        surface_solid = "#FFFFFF"
        border = "rgba(99, 102, 241, 0.16)"
        text_primary = "#0F172A"
        text_muted = "#475569"
        shadow = "0 8px 24px rgba(15, 23, 42, 0.06)"
        chip_bg = "#EEF2FF"
        chip_text = "#3730A3"
        chat_ai_bg = "#FFFFFF"
        chat_user_bg = "linear-gradient(135deg, #1D4ED8 0%, #7C3AED 100%)"

    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: {text_primary};
}}

h1, h2, h3, .jakarta {{
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
}}

.stApp {{
    background: {bg};
    color: {text_primary};
    transition: background 0.25s ease;
}}

section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #0A1128 0%, #111C44 55%, #1E1B4B 100%);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}}

section[data-testid="stSidebar"] * {{
    color: #E2E8F0 !important;
}}

section[data-testid="stSidebar"] .stRadio > div > label {{
    border-radius: 10px;
    padding: 0.42rem 0.65rem;
    margin-bottom: 0.2rem;
    transition: background 0.18s ease, transform 0.15s ease;
}}

section[data-testid="stSidebar"] .stRadio > div > label:hover {{
    background: rgba(99, 102, 241, 0.22);
    transform: translateX(3px);
}}

@keyframes fadeSlideUp {{
    from {{ opacity: 0; transform: translateY(10px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}

.pt-header {{
    background: {surface};
    backdrop-filter: blur(12px);
    border: 1px solid {border};
    border-radius: 16px;
    padding: 1.15rem 1.4rem;
    box-shadow: {shadow};
    margin-bottom: 1rem;
    animation: fadeSlideUp 0.28s ease-out both;
}}

.pt-hero {{
    background: linear-gradient(135deg, #0F172A 0%, #1D4ED8 52%, #7C3AED 100%);
    color: #FFFFFF;
    padding: 1.85rem 2.1rem;
    border-radius: 18px;
    box-shadow: 0 16px 36px rgba(29, 78, 216, 0.22);
    margin-bottom: 1.25rem;
    animation: fadeSlideUp 0.35s ease-out both;
}}

.pt-badge {{
    display: inline-block;
    background: rgba(6, 182, 212, 0.22);
    color: #A5F3FC;
    border: 1px solid rgba(165, 243, 252, 0.35);
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.76rem;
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
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
    animation: fadeSlideUp 0.38s ease-out both;
    height: 100%;
    position: relative;
    overflow: hidden;
}}

.pt-kpi:hover {{
    transform: translateY(-4px);
    box-shadow: 0 14px 30px rgba(79, 70, 229, 0.16);
    border-color: #6366F1;
}}

.pt-kpi-bar {{
    height: 4px;
    width: 100%;
    border-radius: 999px;
    margin-bottom: 0.7rem;
}}

.pt-kpi-label {{
    font-size: 0.75rem;
    font-weight: 700;
    color: {text_muted};
    text-transform: uppercase;
    letter-spacing: 0.05em;
}}

.pt-kpi-val {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.9rem;
    font-weight: 800;
    color: {text_primary};
    margin: 0.22rem 0;
    font-variant-numeric: tabular-nums;
}}

.pt-kpi-sub {{
    font-size: 0.78rem;
    font-weight: 600;
    color: #0D9488;
}}

.pt-glass-card {{
    background: {surface};
    backdrop-filter: blur(10px);
    border: 1px solid {border};
    border-radius: 16px;
    padding: 1.15rem 1.25rem;
    box-shadow: {shadow};
    margin-bottom: 0.85rem;
    transition: transform 0.18s ease, box-shadow 0.18s ease;
}}

.pt-glass-card:hover {{
    transform: translateY(-2px);
    box-shadow: 0 12px 26px rgba(37, 99, 235, 0.10);
}}

.pt-chip {{
    display: inline-block;
    background: {chip_bg};
    color: {chip_text};
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 600;
    margin-right: 6px;
    margin-bottom: 4px;
}}

.pt-insight {{
    background: {surface_solid};
    border-left: 4px solid #0D9488;
    border-radius: 12px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.55rem;
    box-shadow: {shadow};
    color: {text_primary};
    font-size: 0.92rem;
}}

.chat-user {{
    background: {chat_user_bg};
    color: #FFFFFF;
    padding: 0.85rem 1.1rem;
    border-radius: 16px 16px 4px 16px;
    margin: 0.45rem 0;
    box-shadow: 0 6px 16px rgba(29, 78, 216, 0.20);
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


def render_kpi_card(col, gradient: str, icon: str, label: str, value: str | int, sub: str) -> None:
    col.markdown(
        f"""
        <div class="pt-kpi">
            <div class="pt-kpi-bar" style="background: {gradient};"></div>
            <div class="pt-kpi-label">{icon} {label}</div>
            <div class="pt-kpi-val">{value}</div>
            <div class="pt-kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
