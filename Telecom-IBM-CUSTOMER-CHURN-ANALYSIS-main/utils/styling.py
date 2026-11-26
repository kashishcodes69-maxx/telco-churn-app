"""
styling.py
==========
Custom CSS for the "Telco Churn Intelligence Platform" — enterprise SaaS
look: soft shadows, rounded cards, subtle glassmorphism, restrained color use.
"""

from utils.constants import COLORS


def get_css() -> str:
    c = COLORS
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}}

:root {{
    --primary: {c['primary']};
    --secondary: {c['secondary']};
    --accent: {c['accent']};
    --bg-light: {c['bg_light']};
    --success: {c['success']};
    --warning: {c['warning']};
    --danger: {c['danger']};
}}

/* ---- App shell ---- */
.stApp {{
    background: linear-gradient(180deg, #F8FAFC 0%, #F1F5F9 100%);
}}

section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #0F172A 0%, #1E1B4B 100%);
    border-right: 1px solid rgba(255,255,255,0.06);
}}
section[data-testid="stSidebar"] * {{
    color: #E2E8F0 !important;
}}
section[data-testid="stSidebar"] .stRadio label {{
    padding: 2px 0;
}}

/* ---- Hide default chrome ---- */
#MainMenu {{visibility: hidden;}}
footer {{visibility: hidden;}}
header[data-testid="stHeader"] {{background: transparent;}}

/* ---- Sidebar logo block ---- */
.tci-logo-wrap {{
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 6px 4px 18px 4px;
    border-bottom: 1px solid rgba(255,255,255,0.08);
    margin-bottom: 14px;
}}
.tci-logo-badge {{
    width: 42px; height: 42px;
    border-radius: 12px;
    background: linear-gradient(135deg, {c['primary']}, {c['secondary']});
    display: flex; align-items: center; justify-content: center;
    font-weight: 800; font-size: 15px; color: white;
    box-shadow: 0 4px 14px rgba(79,70,229,0.45);
    flex-shrink: 0;
}}
.tci-logo-title {{
    font-weight: 700; font-size: 15px; color: #F8FAFC; line-height: 1.2;
}}
.tci-logo-sub {{
    font-size: 11.5px; color: #94A3B8; line-height: 1.2;
}}
.tci-sidebar-footer {{
    position: relative;
    margin-top: 24px;
    padding-top: 14px;
    border-top: 1px solid rgba(255,255,255,0.08);
    font-size: 11px;
    color: #64748B;
    line-height: 1.6;
}}
.tci-badge-pill {{
    display: inline-block;
    background: rgba(79,70,229,0.18);
    color: #A5B4FC !important;
    border: 1px solid rgba(129,140,248,0.35);
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 10.5px;
    font-weight: 600;
    margin-right: 6px;
}}

/* ---- Hero header ---- */
.tci-hero {{
    background: linear-gradient(120deg, #4F46E5 0%, #7C3AED 55%, #06B6D4 130%);
    border-radius: 20px;
    padding: 34px 38px;
    color: white;
    margin-bottom: 26px;
    box-shadow: 0 12px 34px rgba(79,70,229,0.28);
    position: relative;
    overflow: hidden;
}}
.tci-hero h1 {{
    font-size: 30px; font-weight: 800; margin: 0 0 6px 0; letter-spacing: -0.02em;
}}
.tci-hero p {{
    font-size: 15px; opacity: 0.92; margin: 0; font-weight: 400;
}}

/* ---- Page header (non-hero) ---- */
.tci-page-header h1 {{
    font-size: 26px; font-weight: 800; color: #0F172A; margin-bottom: 2px; letter-spacing: -0.01em;
}}
.tci-page-header p {{
    font-size: 14.5px; color: #64748B; margin-top: 0;
}}

/* ---- Cards ---- */
.tci-card {{
    background: rgba(255,255,255,0.85);
    backdrop-filter: blur(6px);
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 20px 22px;
    box-shadow: 0 1px 3px rgba(15,23,42,0.04), 0 8px 20px rgba(15,23,42,0.03);
    height: 100%;
}}

.tci-kpi-card {{
    background: white;
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 1px 2px rgba(15,23,42,0.04);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}}
.tci-kpi-card:hover {{
    transform: translateY(-2px);
    box-shadow: 0 10px 24px rgba(15,23,42,0.08);
}}
.tci-kpi-label {{
    font-size: 12.5px; color: #64748B; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em;
    display: flex; align-items: center; gap: 6px;
}}
.tci-kpi-value {{
    font-size: 27px; font-weight: 800; color: #0F172A; margin-top: 6px; letter-spacing: -0.02em;
}}
.tci-kpi-delta {{
    font-size: 12px; font-weight: 600; margin-top: 4px;
}}
.tci-kpi-icon {{
    width: 34px; height: 34px; border-radius: 10px;
    display:flex; align-items:center; justify-content:center;
    font-size: 16px;
}}

/* ---- Section titles ---- */
.tci-section-title {{
    font-size: 17px; font-weight: 700; color: #0F172A; margin: 8px 0 2px 0;
}}
.tci-section-sub {{
    font-size: 13px; color: #64748B; margin-bottom: 12px;
}}

/* ---- Risk result card ---- */
.tci-risk-card {{
    border-radius: 18px;
    padding: 28px 30px;
    color: white;
    box-shadow: 0 14px 32px rgba(15,23,42,0.16);
}}
.tci-risk-card h2 {{
    font-size: 26px; font-weight: 800; margin: 0 0 4px 0; letter-spacing: -0.01em;
}}
.tci-risk-card p {{
    margin: 0; opacity: 0.95; font-size: 14.5px;
}}
.tci-risk-high {{ background: linear-gradient(120deg, #DC2626, #B91C1C); }}
.tci-risk-medium {{ background: linear-gradient(120deg, #D97706, #B45309); }}
.tci-risk-low {{ background: linear-gradient(120deg, #16A34A, #15803D); }}

/* ---- Pills / badges ---- */
.tci-pill {{
    display: inline-block;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
}}
.tci-pill-risk {{ background: rgba(220,38,38,0.1); color: #B91C1C; }}
.tci-pill-protect {{ background: rgba(22,163,74,0.1); color: #15803D; }}

/* ---- Recommendation item ---- */
.tci-rec-item {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-left: 3px solid {c['primary']};
    border-radius: 10px;
    padding: 12px 14px;
    margin-bottom: 8px;
    font-size: 13.5px;
    color: #1E293B;
}}

/* ---- Buttons ---- */
.stButton > button {{
    background: linear-gradient(120deg, {c['primary']}, {c['secondary']});
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.6rem 1.4rem;
    font-weight: 600;
    font-size: 14.5px;
    box-shadow: 0 4px 14px rgba(79,70,229,0.28);
    transition: transform 0.12s ease;
}}
.stButton > button:hover {{
    transform: translateY(-1px);
    box-shadow: 0 8px 20px rgba(79,70,229,0.36);
}}

/* ---- Tabs ---- */
.stTabs [data-baseweb="tab-list"] {{ gap: 4px; }}
.stTabs [data-baseweb="tab"] {{
    border-radius: 8px 8px 0 0;
    font-weight: 600;
    font-size: 13.5px;
}}

/* ---- Dataframe / expander polish ---- */
[data-testid="stExpander"] {{
    border-radius: 12px;
    border: 1px solid #E2E8F0;
}}

/* ---- Divider ---- */
.tci-divider {{
    height: 1px;
    background: #E2E8F0;
    margin: 22px 0;
    border: none;
}}

/* ---- Footer note ---- */
.tci-footnote {{
    font-size: 11.5px;
    color: #94A3B8;
    margin-top: 6px;
}}
</style>
"""
