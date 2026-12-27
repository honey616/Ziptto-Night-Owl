
import streamlit as st
import pandas as pd
import sqlite3
import html
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# =====================================================
# CONFIG
# =====================================================

st.set_page_config(
    page_title="Ziptto | Night Owl Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "zippto_night_owl.db"

# =====================================================
# CUSTOM PROFESSIONAL CSS
# =====================================================

st.markdown("""
<style>
/* =====================================================
   ZIPTTO NIGHT OWL — NAVY / BLUE / PURPLE DESIGN
   ===================================================== */

:root {
    --page: #071126;
    --panel: #101d3b;
    --panel-2: #14234a;
    --blue: #2563eb;
    --blue-light: #60a5fa;
    --purple: #8b5cf6;
    --text: #f8fafc;
    --muted: #b8c5df;
    --border: rgba(148, 163, 255, 0.30);
}

.stApp {
    background:
        radial-gradient(ellipse at 88% 0%, rgba(91, 33, 182, .18), transparent 34%),
        linear-gradient(145deg, #071126 0%, #0a1530 52%, #10123a 100%);
    color: var(--text);
}

/* Remove Streamlit top chrome and sidebar */
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
}

.block-container {
    max-width: 1680px;
    padding: 0 1.8rem 3rem 1.8rem !important;
}

/* Remove ALL Streamlit top spacing so the header starts at the very top */
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
[data-testid="stAppViewBlockContainer"],
section.main,
section.main > div,
.main .block-container,
.block-container {
    padding-top: 0 !important;
    margin-top: 0 !important;
}

/* Streamlit inserts a vertical gap before the first markdown block.
   Collapse that gap without changing the dashboard content below. */
.main .block-container > div:first-child,
[data-testid="stMainBlockContainer"] > div:first-child {
    margin-top: 0 !important;
    padding-top: 0 !important;
}

/* Typography */
h1, h2, h3, h4 {
    color: #f8fafc !important;
    font-weight: 750 !important;
    letter-spacing: -0.35px;
}
p, label, [data-testid="stCaptionContainer"] {
    color: var(--muted);
}

/* Slim full-width dashboard navigation header */
.hero-header {
    position: relative;
    isolation: isolate;
    overflow: hidden;
    display: grid;
    grid-template-columns: minmax(280px, 0.9fr) 1px minmax(500px, 1.5fr);
    align-items: center;
    column-gap: clamp(22px, 3vw, 48px);
    width: calc(100% + 3.6rem);
    min-height: 72px;
    box-sizing: border-box;
    padding: 10px clamp(24px, 2.2vw, 38px);
    margin: 0 -1.8rem 28px;
    margin-top: 0 !important;
    border: 0;
    border-bottom: 1px solid rgba(147, 197, 253, .45);
    border-radius: 0;
    background: linear-gradient(105deg, #123b83 0%, #1d3284 48%, #6422bd 100%);
    box-shadow: 0 5px 18px rgba(2, 6, 23, .24);
}
.hero-header:before {
    content: "";
    position: absolute;
    z-index: -1;
    width: 38%;
    height: 150%;
    right: -5%;
    top: -82%;
    border: 1px solid rgba(216, 180, 254, .22);
    border-radius: 50%;
    transform: rotate(-12deg);
    pointer-events: none;
}
.hero-brand {
    min-width: 0;
    display: flex;
    align-items: center;
    gap: 0;
    position: relative;
    z-index: 1;
}
.hero-title {
    color: #ffffff;
    font-size: clamp(22px, 1.8vw, 29px);
    line-height: 1.1;
    font-weight: 850;
    letter-spacing: -1px;
    white-space: nowrap;
}
.hero-divider {
    width: 1px;
    height: 40px;
    background: rgba(224, 231, 255, .85);
    justify-self: center;
}
.hero-right {
    color: #f8faff;
    font-size: clamp(12px, .95vw, 16px);
    line-height: 1.35;
    letter-spacing: .1px;
    text-align: center;
    font-weight: 650;
    position: relative;
    z-index: 1;
    white-space: nowrap;
}
.hero-right span {
    display: inline-block;
    white-space: nowrap;
}
/* Filter panel */
.st-key-filter_panel {
    background: linear-gradient(120deg, rgba(21, 43, 100, .98), rgba(32, 31, 91, .96));
    border: 1px solid rgba(129, 140, 248, .58);
    border-radius: 17px;
    padding: 16px 20px 8px 20px;
    margin: 0 0 22px 0;
    box-shadow: 0 10px 26px rgba(2, 6, 23, .20);
    transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
}
.st-key-filter_panel:hover {
    transform: translateY(-2px);
    border-color: #a78bfa;
    box-shadow: 0 14px 30px rgba(37, 99, 235, .20);
}
.filter-heading {
    color: #ffffff;
    font-size: 19px;
    font-weight: 800;
    margin-bottom: 3px;
}
.filter-caption {
    color: #c7d2fe;
    font-size: 13px;
    margin-bottom: 10px;
}

/* Select boxes */
div[data-baseweb="select"] > div {
    background: #101b36 !important;
    border: 1px solid #6476b8 !important;
    border-radius: 10px !important;
    min-height: 46px;
    transition: box-shadow .18s ease, border-color .18s ease, transform .18s ease;
}
div[data-baseweb="select"] > div:hover,
div[data-baseweb="select"] > div:focus-within {
    border-color: #a78bfa !important;
    box-shadow: 0 0 0 3px rgba(139, 92, 246, .18) !important;
    transform: translateY(-1px);
}
div[data-baseweb="select"] * {
    color: #f8fafc !important;
}

/* KPI cards */
[data-testid="stMetric"] {
    min-height: 122px;
    padding: 20px 22px;
    border-radius: 17px;
    border: 1px solid rgba(96, 165, 250, .65);
    background: linear-gradient(135deg, #102d68 0%, #172554 100%);
    box-shadow: 0 10px 24px rgba(2, 6, 23, .22);
    transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
}
[data-testid="stMetric"]:nth-child(even) {
    background: linear-gradient(135deg, #30206f 0%, #1e1b4b 100%);
    border-color: rgba(167, 139, 250, .72);
}
[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    border-color: #c4b5fd !important;
    box-shadow: 0 16px 32px rgba(59, 130, 246, .24);
}
[data-testid="stMetricLabel"] {
    color: #dbeafe !important;
    font-size: 14px !important;
    font-weight: 600;
}
[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-size: clamp(24px, 2.2vw, 34px) !important;
    font-weight: 850 !important;
}
[data-testid="stMetricDelta"] { color: #bfdbfe !important; }

/* Section headings */
.section-accent {
    border-left: 5px solid #8b5cf6;
    padding-left: 14px;
    margin: 8px 0 2px 0;
}
.section-subtitle {
    color: #aebedb;
    margin: 4px 0 18px 0;
    font-size: 13px;
}

/* Charts and dataframes */
div[data-testid="stPlotlyChart"],
div[data-testid="stDataFrame"] {
    background: linear-gradient(145deg, rgba(16, 29, 59, .96), rgba(13, 23, 47, .96));
    border: 1px solid rgba(100, 116, 181, .38);
    border-radius: 16px;
    padding: 10px;
    box-shadow: 0 8px 22px rgba(2, 6, 23, .16);
    transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
}
div[data-testid="stPlotlyChart"]:hover,
div[data-testid="stDataFrame"]:hover {
    transform: translateY(-3px);
    border-color: #818cf8;
    box-shadow: 0 14px 28px rgba(37, 99, 235, .18);
}

/* Navigation buttons — five equal-width pill-like buttons */
div[data-testid="stHorizontalBlock"] div.stButton {
    width: 100%;
}
div[data-testid="stHorizontalBlock"] div.stButton > button {
    width: 100% !important;
    min-height: 58px !important;
    padding: 10px 8px !important;
    white-space: normal !important;
    border-radius: 13px !important;
    border: 1px solid rgba(129, 140, 248, .58) !important;
    background: linear-gradient(135deg, #142d68, #20205d) !important;
    color: #f8fafc !important;
    font-size: 14px !important;
    font-weight: 750 !important;
    box-shadow: 0 6px 15px rgba(2, 6, 23, .18);
    transition: transform .18s ease, box-shadow .18s ease, background .18s ease, border-color .18s ease !important;
}
div[data-testid="stHorizontalBlock"] div.stButton > button:hover {
    transform: translateY(-3px) !important;
    border-color: #c4b5fd !important;
    background: linear-gradient(135deg, #2563eb, #6d28d9) !important;
    box-shadow: 0 10px 22px rgba(79, 70, 229, .30) !important;
    color: #ffffff !important;
}
div[data-testid="stHorizontalBlock"] div.stButton > button[kind="primary"] {
    background: linear-gradient(110deg, #3b82f6, #6d4de6) !important;
    border-color: #a5b4fc !important;
    color: #ffffff !important;
    box-shadow: 0 8px 20px rgba(59, 130, 246, .28) !important;
}
div.stButton > button:focus,
div.stButton > button:focus-visible {
    outline: 2px solid #c4b5fd !important;
    outline-offset: 2px !important;
}

/* Download and action buttons */
div.stDownloadButton > button {
    width: 100%;
    min-height: 44px;
    color: #ffffff !important;
    background: linear-gradient(110deg, #2563eb, #5b3cc4) !important;
    border: 1px solid #818cf8 !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    transition: transform .18s ease, box-shadow .18s ease !important;
}
div.stDownloadButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 9px 20px rgba(59, 130, 246, .28);
}

/* Dividers and captions */
hr {
    border-color: rgba(148, 163, 184, .28) !important;
    margin: 24px 0 !important;
}
[data-testid="stCaptionContainer"] {
    color: #aebedb !important;
}

/* Responsive layout */
@media (max-width: 900px) {
    .block-container { padding: 1rem 1rem 2rem 1rem; }
    .hero-header {
        grid-template-columns: 1fr;
        row-gap: 8px;
        min-height: 68px;
        padding: 12px 18px;
        margin-left: -1rem;
        margin-right: -1rem;
        width: calc(100% + 2rem);
    }
    .hero-brand { justify-content: center; }
    .hero-divider { display: none; }
    .hero-right {
        font-size: 11px;
        line-height: 1.7;
        white-space: normal;
        text-align: center;
    }
    .hero-title { white-space: normal; font-size: 22px; }
    div[data-testid="stHorizontalBlock"] div.stButton > button {
        min-height: 66px !important;
        font-size: 12px !important;
    }
}
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        transition-duration: .01ms !important;
        animation-duration: .01ms !important;
    }
}
/* FINAL TOP-GAP FIX: Streamlit leaves a 16px strip above the first block. */
[data-testid="stAppViewContainer"] {
    padding-top: 0 !important;
    margin-top: 0 !important;
}
[data-testid="stMain"] {
    padding-top: 0 !important;
    margin-top: 0 !important;
}
[data-testid="stMainBlockContainer"],
[data-testid="stAppViewBlockContainer"],
.main .block-container {
    padding-top: 0 !important;
    margin-top: -16px !important;
}
/* FIXED TOP NAVIGATION:
   Header stays pinned to the viewport while the dashboard content scrolls underneath. */
.hero-header {
    position: fixed !important;
    top: 0 !important;
    left: 0 !important;
    right: 0 !important;
    width: 100vw !important;
    min-height: 72px !important;
    margin: 0 !important;
    z-index: 99999 !important;
    box-sizing: border-box !important;
}

/* Reserve exactly the header space so the first dashboard panel starts below it.
   The negative Streamlit top offset is cancelled here. */
[data-testid="stMainBlockContainer"],
[data-testid="stAppViewBlockContainer"],
.main .block-container,
.block-container {
    padding-top: 88px !important;
    margin-top: 0 !important;
}

/* Keep the fixed header compact and readable on smaller screens too. */
@media (max-width: 900px) {
    .hero-header {
        min-height: 92px !important;
        grid-template-columns: 1fr !important;
        row-gap: 6px !important;
        padding: 9px 16px !important;
    }
    .hero-brand {
        justify-content: flex-start !important;
    }
    .hero-divider {
        display: none !important;
    }
    .hero-right {
        white-space: normal !important;
        text-align: left !important;
        font-size: 11px !important;
        line-height: 1.4 !important;
    }
    [data-testid="stMainBlockContainer"],
    [data-testid="stAppViewBlockContainer"],
    .main .block-container,
    .block-container {
        padding-top: 108px !important;
    }
}

/* Floating Ask-the-Data chat — anchor both wrappers to the viewport.
   Explicit wrapper dimensions prevent Streamlit's full-width block from
   pushing the launcher to the left edge. */
.st-key-chat_panel {
    position: fixed !important;
    left: auto !important;
    top: auto !important;
    right: 24px !important;
    bottom: 164px !important;
    width: min(440px, calc(100vw - 32px)) !important;
    min-width: 0 !important;
    max-height: min(590px, calc(100vh - 125px)) !important;
    overflow-y: auto !important;
    z-index: 1000000 !important;
    box-sizing: border-box !important;
    background: #101827 !important;
    border: 1px solid rgba(129,140,248,.65) !important;
    border-radius: 18px !important;
    padding: 16px !important;
    box-shadow: 0 18px 55px rgba(0,0,0,.48) !important;
}
.st-key-chat_toggle {
    position: fixed !important;
    left: auto !important;
    top: auto !important;
    right: 24px !important;
    bottom: 90px !important;
    width: 60px !important;
    min-width: 60px !important;
    max-width: 60px !important;
    height: 60px !important;
    margin: 0 !important;
    padding: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    z-index: 1000001 !important;
    background: transparent !important;
}
.st-key-chat_toggle [data-testid="stVerticalBlock"] {
    width: 60px !important;
    min-width: 60px !important;
    gap: 0 !important;
}
.st-key-chat_toggle button {
    width: 58px !important;
    min-width: 58px !important;
    height: 58px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    background: linear-gradient(135deg,#2563eb,#7c3aed) !important;
    border: 1px solid #a5b4fc !important;
    color: white !important;
    font-size: 25px !important;
    box-shadow: 0 8px 25px rgba(37,99,235,.4) !important;
}
/* Integrated message composer: input and send button share one bar. */
.st-key-chat_panel [data-testid="stForm"] {
    border: 1px solid #475569 !important;
    border-radius: 13px !important;
    background: #0b1220 !important;
    padding: 7px 8px !important;
    margin-top: 8px !important;
}
.st-key-chat_panel [data-testid="stForm"] [data-testid="stHorizontalBlock"] {
    align-items: center !important;
    gap: 4px !important;
}
.st-key-chat_panel [data-testid="stTextInput"] input {
    background: #0b1220 !important;
    color: #f8fafc !important;
    border: 1px solid transparent !important;
    border-radius: 9px !important;
    min-height: 46px !important;
    box-shadow: none !important;
    outline: none !important;
}
.st-key-chat_panel [data-testid="stTextInput"] > div {
    border: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
    padding: 0 !important;
}
.st-key-chat_panel [data-testid="stTextInput"] input:focus {
    border: 1px solid #8b5cf6 !important;
    box-shadow: 0 0 0 2px rgba(139,92,246,.18) !important;
}
.st-key-chat_panel [data-testid="stFormSubmitButton"] button {
    min-height: 44px !important;
    width: 44px !important;
    min-width: 44px !important;
    padding: 0 !important;
    border-radius: 10px !important;
    background: linear-gradient(135deg,#2563eb,#6d28d9) !important;
    color: #ffffff !important;
    border: 0 !important;
    font-size: 20px !important;
}
.st-key-chat_panel div.stButton > button {
    border-radius: 11px !important;
    min-height: 42px !important;
}
.st-key-chat_panel .st-key-chat_send button {
    background: linear-gradient(110deg,#2563eb,#6d28d9) !important;
    color: white !important;
    border: 0 !important;
}
.st-key-chat_panel .st-key-chat_close button,
.st-key-chat_panel .st-key-chat_refresh button {
    background: #1e293b !important;
    color: #e2e8f0 !important;
    border: 1px solid #475569 !important;
}
.chat-user-bubble {
    margin: 10px 0 10px auto;
    max-width: 88%;
    padding: 11px 14px;
    color: #eff6ff;
    background: linear-gradient(135deg,#1d4ed8,#3347a8);
    border: 1px solid rgba(147,197,253,.45);
    border-radius: 15px 15px 4px 15px;
    overflow-wrap: anywhere;
}
.chat-ai-bubble {
    margin: 8px auto 12px 0;
    max-width: 94%;
    padding: 12px 14px;
    color: #f5f3ff;
    background: linear-gradient(135deg,#312e81,#164e63);
    border: 1px solid rgba(167,139,250,.45);
    border-radius: 15px 15px 15px 4px;
    overflow-wrap: anywhere;
}
.chat-subtitle { color:#94a3b8; font-size:13px; margin:2px 0 12px; }
@media (max-width: 600px) {
    .st-key-chat_panel {
        right: 12px !important;
        bottom: 154px !important;
        width: calc(100vw - 24px) !important;
        max-height: calc(100vh - 105px) !important;
    }
    .st-key-chat_toggle { right: 16px !important; bottom: 82px !important; }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# DATABASE
# =====================================================

@st.cache_data
def load_data():
    conn = sqlite3.connect(DB_PATH)

    orders = pd.read_sql_query(
        "SELECT * FROM analysis_delivered_orders",
        conn
    )

    refunds = pd.read_sql_query(
        "SELECT * FROM analysis_refunds",
        conn
    )

    stores = pd.read_sql_query(
        "SELECT * FROM stores",
        conn
    )

    experiment = pd.read_sql_query(
        "SELECT * FROM experiment_assignment",
        conn
    )

    rider_cost = pd.read_sql_query(
        "SELECT * FROM cost_rider_by_hour",
        conn
    )

    conn.close()

    return orders, refunds, stores, experiment, rider_cost


orders, refunds, stores, experiment, rider_cost = load_data()

orders = orders[orders["since_launch"] == 1].copy()
refunds = refunds[refunds["original_since_launch"] == 1].copy()

# =====================================================
# HELPER FUNCTIONS
# =====================================================

def section_title(title, subtitle=None):
    st.markdown(
        f'<div class="section-accent"><h2 style="margin:0">{title}</h2></div>',
        unsafe_allow_html=True
    )
    if subtitle:
        st.markdown(
            f'<div class="section-subtitle">{subtitle}</div>',
            unsafe_allow_html=True
        )


def chart_style(fig, height=380):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color="#DCE7FF",
            size=12
        ),
        title=dict(
            font=dict(color="#F8FAFC", size=16),
            x=0.02,
            xanchor="left"
        ),
        margin=dict(l=25, r=25, t=58, b=35),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color="#DCE7FF")
        ),
        colorway=["#60A5FA", "#8B5CF6", "#22D3EE", "#F472B6", "#A3E635"]
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        color="#C7D2FE",
        title_font=dict(color="#C7D2FE")
    )
    fig.update_yaxes(
        gridcolor="rgba(148, 163, 184, .18)",
        zerolinecolor="rgba(148, 163, 184, .35)",
        color="#C7D2FE",
        title_font=dict(color="#C7D2FE")
    )
    return fig

# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div class="hero-header">
    <div class="hero-brand">
        <div class="hero-title">Ziptto Night Owl</div>
    </div>
    <div class="hero-divider" aria-hidden="true"></div>
    <div class="hero-right">
        <span>Delivery Performance</span>&nbsp; · &nbsp;
        <span>Revenue Analytics</span>&nbsp; · &nbsp;
        <span>Night Operations</span>&nbsp; · &nbsp;
        <span>Profitability</span>
    </div>
</div>
""", unsafe_allow_html=True)


# =====================================================
# TOP DASHBOARD FILTER PANEL (NO SIDEBAR)
# =====================================================

city_options = ["All Cities"] + sorted(
    orders["city"].dropna().unique().tolist()
)

period_options = ["All Periods", "Day", "Night"]

# Prepare filter dimensions without modifying the original source data.
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], errors="coerce"
)
orders["order_hour"] = pd.to_numeric(
    orders["order_hour"], errors="coerce"
)
orders["week_start"] = (
    orders["created_at_ist"].dt.normalize()
    - pd.to_timedelta(orders["created_at_ist"].dt.dayofweek, unit="D")
).dt.strftime("%Y-%m-%d")

hour_band_map = {
    "00–03": [0, 1, 2, 3],
    "04–05": [4, 5],
    "06–21": list(range(6, 22)),
    "22–23": [22, 23],
}
orders["hour_band"] = orders["order_hour"].map(
    lambda hour: next(
        (band for band, hours in hour_band_map.items() if hour in hours),
        None
    ) if pd.notna(hour) else None
)

week_values = sorted(orders["week_start"].dropna().unique().tolist())
week_options = ["All Weeks"] + week_values
hour_band_options = ["All Hour Bands"] + list(hour_band_map.keys())
experiment_options = ["All Groups", "control", "free_delivery"]

# Keep the selected filters stable across reruns.
filter_defaults = {
    "dashboard_city": "All Cities",
    "dashboard_period": "All Periods",
    "dashboard_hour_band": "All Hour Bands",
    "dashboard_week": "All Weeks",
    "dashboard_experiment_group": "All Groups",
}
for state_key, default_value in filter_defaults.items():
    if state_key not in st.session_state:
        st.session_state[state_key] = default_value

with st.container(key="filter_panel"):
    st.markdown("""
    <div class="filter-heading">Dashboard Filters</div>
    <div class="filter-caption">
        Refine the business view by city, period, hour band, week and experiment group.
    </div>
    """, unsafe_allow_html=True)

    filter_row1 = st.columns(3)
    filter_row2 = st.columns(2)

    with filter_row1[0]:
        selected_city = st.selectbox(
            "Select City",
            city_options,
            key="dashboard_city"
        )

    with filter_row1[1]:
        selected_period = st.selectbox(
            "Select Order Period",
            period_options,
            key="dashboard_period"
        )

    with filter_row1[2]:
        selected_hour_band = st.selectbox(
            "Select Hour Band",
            hour_band_options,
            key="dashboard_hour_band"
        )

    with filter_row2[0]:
        selected_week = st.selectbox(
            "Select Week",
            week_options,
            key="dashboard_week"
        )

    with filter_row2[1]:
        selected_experiment_group = st.selectbox(
            "Select Experiment Group",
            experiment_options,
            key="dashboard_experiment_group"
        )

st.divider()


# =====================================================
# APPLY FILTERS
# =====================================================

filtered = orders.copy()
filtered_refunds = refunds.copy()

if selected_city != "All Cities":
    filtered = filtered[
        filtered["city"] == selected_city
    ]
    filtered_refunds = filtered_refunds[
        filtered_refunds["original_city"] == selected_city
    ]

if selected_period != "All Periods":
    filtered = filtered[
        filtered["order_period"] == selected_period
    ]
    filtered_refunds = filtered_refunds[
        filtered_refunds["original_order_period"] == selected_period
    ]

if selected_hour_band != "All Hour Bands":
    filtered = filtered[
        filtered["hour_band"] == selected_hour_band
    ]
    # Refund datasets may carry the original order hour. Apply the same
    # filter only when that source field is available.
    refund_hour_col = next(
        (col for col in ["original_order_hour", "order_hour"] if col in filtered_refunds.columns),
        None
    )
    if refund_hour_col:
        refund_hours = pd.to_numeric(filtered_refunds[refund_hour_col], errors="coerce")
        filtered_refunds = filtered_refunds[
            refund_hours.isin(hour_band_map[selected_hour_band])
        ]

if selected_week != "All Weeks":
    filtered = filtered[
        filtered["week_start"] == selected_week
    ]
    # Use original-order date fields where available for refund alignment.
    refund_date_col = next(
        (col for col in ["original_created_at_ist", "original_order_date",
                         "created_at_ist", "order_date"] if col in filtered_refunds.columns),
        None
    )
    if refund_date_col:
        refund_dates = pd.to_datetime(
            filtered_refunds[refund_date_col], errors="coerce"
        )
        refund_week = (
            refund_dates.dt.normalize()
            - pd.to_timedelta(refund_dates.dt.dayofweek, unit="D")
        ).dt.strftime("%Y-%m-%d")
        filtered_refunds = filtered_refunds[refund_week == selected_week]

if selected_experiment_group != "All Groups":
    if not {"customer_id", "experiment_group"}.issubset(experiment.columns):
        st.warning("Experiment group filter unavailable: required assignment columns are missing.")
    else:
        selected_customers = set(
            experiment.loc[
                experiment["experiment_group"] == selected_experiment_group,
                "customer_id"
            ].dropna()
        )
        filtered = filtered[
            filtered["customer_id"].isin(selected_customers)
        ]
        if "customer_id" in filtered_refunds.columns:
            filtered_refunds = filtered_refunds[
                filtered_refunds["customer_id"].isin(selected_customers)
            ]

# =====================================================
# MAIN KPI CALCULATIONS
# =====================================================

total_orders = len(filtered)

delivered_gmv = filtered["gmv"].sum()

refund_amount = abs(filtered_refunds["gmv"].sum())

net_gmv = delivered_gmv - refund_amount

aov = delivered_gmv / total_orders if total_orders else 0

night_orders = len(
    filtered[filtered["order_period"] == "Night"]
)

night_share = (
    night_orders / total_orders * 100
    if total_orders else 0
)

# =====================================================
# NAVIGATION TABS
# =====================================================

nav_items = [
    ("📊 Overview", "overview"),
    ("💰 Revenue Analytics", "revenue"),
    ("⚙️ Operations", "operations"),
    ("📈 Profitability", "profitability"),
    ("👥 Customers & Experiments", "customers"),
]

if "active_dashboard_section" not in st.session_state:
    st.session_state["active_dashboard_section"] = "overview"

nav_columns = st.columns(5, gap="small")

for nav_col, (nav_label, nav_key) in zip(nav_columns, nav_items):
    with nav_col:
        is_active = st.session_state["active_dashboard_section"] == nav_key
        if st.button(
            nav_label,
            key=f"nav_{nav_key}",
            use_container_width=True,
            type="primary" if is_active else "secondary"
        ):
            st.session_state["active_dashboard_section"] = nav_key
            st.rerun()

active_section = st.session_state["active_dashboard_section"]


# =====================================================
# TAB 1: OVERVIEW
# =====================================================

if active_section == "overview":

    section_title(
        "Executive Overview",
        "Key business performance indicators for the selected filters."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Delivered Orders",
        f"{total_orders:,}"
    )

    c2.metric(
        "Net GMV",
        f"₹{net_gmv:,.0f}"
    )

    c3.metric(
        "Average Order Value",
        f"₹{aov:,.2f}"
    )

    c4.metric(
        "Night Order Share",
        f"{night_share:.2f}%"
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        city_delivered = (
            filtered.groupby("city", as_index=False)
            .agg(delivered_gmv=("gmv", "sum"))
        )

        city_refunds = (
            filtered_refunds.groupby(
                "original_city", as_index=False
            )
            .agg(refund_gmv=("gmv", "sum"))
            .rename(columns={"original_city": "city"})
        )

        city_data = city_delivered.merge(
            city_refunds,
            on="city",
            how="left"
        )

        city_data["refund_gmv"] = (
            city_data["refund_gmv"].fillna(0)
        )

        city_data["net_gmv"] = (
            city_data["delivered_gmv"]
            + city_data["refund_gmv"]
        )

        fig = px.bar(
            city_data.sort_values("net_gmv"),
            x="net_gmv",
            y="city",
            orientation="h",
            text="net_gmv",
            title="Net GMV by City",
            color="net_gmv",
            color_continuous_scale="Blues"
        )

        fig.update_traces(
            texttemplate="₹%{x:,.0f}",
            textposition="outside"
        )

        st.plotly_chart(
            chart_style(fig, 380),
            use_container_width=True
        )

    with col2:

        period_counts = (
            filtered.groupby("order_period")
            .size()
            .reset_index(name="orders")
        )

        fig = px.pie(
            period_counts,
            names="order_period",
            values="orders",
            hole=0.65,
            title="Night vs Day Order Distribution",
            color="order_period",
            color_discrete_map={
                "Day": "#3B82F6",
                "Night": "#A78BFA"
            }
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label"
        )

        st.plotly_chart(
            chart_style(fig, 380),
            use_container_width=True
        )

    st.divider()

    section_title("Business Highlights")

    h1, h2, h3 = st.columns(3)

    h1.metric("Refund Amount", f"₹{refund_amount:,.0f}")
    h2.metric("Night Orders", f"{night_orders:,}")
    h3.metric("Total Cities", f"{filtered['city'].nunique()}")


# =====================================================
# TAB 2: REVENUE ANALYTICS
# =====================================================

if active_section == "revenue":

    section_title(
        "Revenue & Sales Analytics",
        "Understand revenue distribution and average order value."
    )

    city_revenue = (
        filtered.groupby("city", as_index=False)
        .agg(
            orders=("order_id", "count"),
            delivered_gmv=("gmv", "sum")
        )
    )

    city_refund = (
        filtered_refunds.groupby("original_city", as_index=False)
        .agg(refund_gmv=("gmv", "sum"))
        .rename(columns={"original_city": "city"})
    )

    city_revenue = city_revenue.merge(
        city_refund,
        on="city",
        how="left"
    )

    city_revenue["refund_gmv"] = (
        city_revenue["refund_gmv"].fillna(0)
    )

    city_revenue["net_gmv"] = (
        city_revenue["delivered_gmv"]
        + city_revenue["refund_gmv"]
    )

    city_revenue["aov"] = (
        city_revenue["delivered_gmv"]
        / city_revenue["orders"]
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            city_revenue,
            x="city",
            y="net_gmv",
            title="City-wise Net GMV",
            color="city",
            text_auto=".2s"
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    with col2:

        fig = px.bar(
            city_revenue,
            x="city",
            y="aov",
            title="Average Order Value by City",
            color="city",
            text_auto=".2f"
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    st.subheader("Revenue Details")

    st.dataframe(
        city_revenue.round(2),
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# TAB 3: OPERATIONS
# =====================================================

if active_section == "operations":

    section_title(
        "Night vs Day Operations",
        "Compare delivery performance and customer ordering patterns."
    )

    period_data = (
        filtered.groupby("order_period")
        .agg(
            total_orders=("order_id", "count"),
            total_gmv=("gmv", "sum"),
            average_order_value=("gmv", "mean")
        )
        .reset_index()
    )

    temp = filtered.copy()

    temp["on_time"] = (
        temp["delivered_minutes"]
        <= temp["promised_minutes"]
    )

    on_time_data = (
        temp.groupby("order_period")
        .agg(
            on_time_orders=("on_time", "sum")
        )
        .reset_index()
    )

    period_data = period_data.merge(
        on_time_data,
        on="order_period",
        how="left"
    )

    period_data["on_time_percentage"] = (
        period_data["on_time_orders"]
        / period_data["total_orders"] * 100
    )

    c1, c2 = st.columns(2)

    with c1:

        fig = px.bar(
            period_data,
            x="order_period",
            y="total_orders",
            color="order_period",
            text_auto=True,
            title="Order Volume Comparison",
            color_discrete_map={
                "Day": "#3B82F6",
                "Night": "#A78BFA"
            }
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    with c2:

        fig = px.bar(
            period_data,
            x="order_period",
            y="on_time_percentage",
            color="order_period",
            text_auto=".2f",
            title="On-time Delivery Performance (%)",
            color_discrete_map={
                "Day": "#3B82F6",
                "Night": "#A78BFA"
            }
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    st.subheader("Operations Performance Table")

    st.dataframe(
        period_data.round(2),
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# TAB 4: PROFITABILITY
# =====================================================

if active_section == "profitability":

    section_title(
        "Contribution & Profitability",
        "Contribution margin includes gross margin, delivery fee, "
        "packaging, rider costs and night store fixed costs."
    )

    margin_data = filtered.merge(
        rider_cost,
        left_on="order_hour",
        right_on="hour",
        how="left"
    )

    margin_data["variable_contribution"] = (
        (margin_data["gmv"] - margin_data["discount"]) * 0.22
        + margin_data["delivery_fee"]
        - 7.0
        - margin_data["rider_cost_per_order"]
    )

    night_store_counts = (
        stores[stores["night_enabled"] == 1]
        .groupby("city")
        .size()
        .to_dict()
    )

    margin_results = []

    for period, group in margin_data.groupby("order_period"):

        count = len(group)

        variable = group["variable_contribution"].sum()

        if period == "Night":

            if selected_city == "All Cities":
                store_count = int(stores["night_enabled"].sum())
            else:
                store_count = night_store_counts.get(
                    selected_city, 0
                )

            fixed_cost = store_count * 57 * 2300

        else:
            fixed_cost = 0

        total_contribution = variable - fixed_cost

        margin_results.append({
            "Period": period,
            "Orders": count,
            "Variable Contribution": variable,
            "Night Fixed Cost": fixed_cost,
            "Total Contribution": total_contribution,
            "Margin per Order": (
                total_contribution / count if count else 0
            )
        })

    margin_df = pd.DataFrame(margin_results)

    st.dataframe(
        margin_df.round(2),
        use_container_width=True,
        hide_index=True
    )

    if not margin_df.empty:

        fig = px.bar(
            margin_df,
            x="Period",
            y="Margin per Order",
            color="Period",
            text_auto=".2f",
            title="Contribution Margin per Order",
            color_discrete_map={
                "Day": "#3B82F6",
                "Night": "#A78BFA"
            }
        )

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color="#F87171"
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    st.divider()

    st.subheader("City-wise Night Profitability")

    night_margin = margin_data[
        margin_data["order_period"] == "Night"
    ].copy()

    if not night_margin.empty:

        city_margin = (
            night_margin.groupby("city")
            .agg(
                orders=("order_id", "count"),
                variable_contribution=(
                    "variable_contribution", "sum"
                )
            )
            .reset_index()
        )

        city_margin["night_stores"] = (
            city_margin["city"]
            .map(night_store_counts)
            .fillna(0)
        )

        city_margin["fixed_cost"] = (
            city_margin["night_stores"] * 57 * 2300
        )

        city_margin["margin_per_order"] = (
            city_margin["variable_contribution"]
            - city_margin["fixed_cost"]
        ) / city_margin["orders"]

        fig = px.bar(
            city_margin.sort_values("margin_per_order"),
            x="margin_per_order",
            y="city",
            orientation="h",
            color="margin_per_order",
            text="margin_per_order",
            title="Night Margin by City",
            color_continuous_scale="RdYlGn"
        )

        fig.update_traces(
            texttemplate="₹%{x:.2f}",
            textposition="outside"
        )

        fig.add_vline(
            x=0,
            line_dash="dash",
            line_color="white"
        )

        st.plotly_chart(
            chart_style(fig, 420),
            use_container_width=True
        )

        st.dataframe(
            city_margin.round(2).sort_values(
                "margin_per_order"
            ),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No night orders available for selected filters.")


# =====================================================
# TAB 5: CUSTOMERS & EXPERIMENTS
# =====================================================

if active_section == "customers":

    section_title(
        "Customer Retention & Experiment Analysis",
        "Night repeat behaviour and free delivery experiment."
    )

    night_customer_orders = (
        filtered[filtered["order_period"] == "Night"]
        .groupby("customer_id")
        .size()
    )

    total_customers = len(night_customer_orders)

    repeat_customers = int(
        (night_customer_orders >= 2).sum()
    )

    repeat_rate = (
        repeat_customers / total_customers * 100
        if total_customers else 0
    )

    a, b, c = st.columns(3)

    a.metric("Night Customers", f"{total_customers:,}")
    b.metric("Repeat Customers", f"{repeat_customers:,}")
    c.metric("Repeat Rate", f"{repeat_rate:.2f}%")

    st.divider()

    st.subheader("Refund Rate Analysis")

    refund_summary = (
        filtered_refunds.groupby("original_order_period")
        .agg(
            refund_gmv=("gmv", lambda x: abs(x.sum()))
        )
        .reset_index()
    )

    delivered_summary = (
        filtered.groupby("order_period")
        .agg(delivered_gmv=("gmv", "sum"))
        .reset_index()
    )

    refund_summary = refund_summary.merge(
        delivered_summary,
        left_on="original_order_period",
        right_on="order_period",
        how="left"
    )

    if not refund_summary.empty:

        refund_summary["refund_rate"] = (
            refund_summary["refund_gmv"]
            / refund_summary["delivered_gmv"] * 100
        )

        fig = px.bar(
            refund_summary,
            x="original_order_period",
            y="refund_rate",
            color="original_order_period",
            text_auto=".2f",
            title="Refund Rate: Night vs Day"
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

        st.dataframe(
            refund_summary.round(2),
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    st.subheader("Free Delivery Experiment")

    # Experiment is always calculated on the full assigned population.
    experiment_orders = (
        orders[
            orders["order_period"] == "Night"
        ]
        .groupby("customer_id")
        .size()
        .reset_index(name="night_orders")
    )

    exp_data = experiment.merge(
        experiment_orders,
        on="customer_id",
        how="left"
    )

    exp_data["night_orders"] = (
        exp_data["night_orders"].fillna(0)
    )

    exp_summary = (
        exp_data.groupby("experiment_group")
        .agg(
            assigned_users=("customer_id", "nunique"),
            night_orders=("night_orders", "sum")
        )
        .reset_index()
    )

    exp_summary["orders_per_user"] = (
        exp_summary["night_orders"]
        / exp_summary["assigned_users"]
    )

    st.dataframe(
        exp_summary.round(4),
        use_container_width=True,
        hide_index=True
    )

    if {"control", "free_delivery"}.issubset(
        set(exp_summary["experiment_group"])
    ):

        control = exp_summary.loc[
            exp_summary["experiment_group"] == "control",
            "orders_per_user"
        ].iloc[0]

        treatment = exp_summary.loc[
            exp_summary["experiment_group"] == "free_delivery",
            "orders_per_user"
        ].iloc[0]

        lift = (
            (treatment - control) / control * 100
            if control else 0
        )

        st.metric(
            "Free Delivery Experiment Lift",
            f"{lift:.2f}%"
        )

        st.caption(
            "The experiment is evaluated on the full assigned population (intention-to-treat); "
            "dashboard filters do not change the experiment test population."
        )

        st.markdown("#### Statistical Significance")

        stat_col1, stat_col2 = st.columns(2)

        with stat_col1:
            st.markdown("**Conversion rate**")
            st.metric("Absolute difference", "+0.35 percentage points")
            st.write("95% CI: −0.43 to +1.14 percentage points")
            st.write("Two-proportion z-test p-value: **0.3773**")
            st.info(
                "The conversion-rate difference is not statistically significant "
                "at the 5% level."
            )

        with stat_col2:
            st.markdown("**Night orders per assigned user**")
            st.metric("Relative lift", "+14.85%")
            st.write("95% bootstrap CI for absolute difference: 0.0671 to 0.1269 orders/user")
            st.write("Welch t-test p-value: **1.66 × 10⁻¹⁰**")
            st.success(
                "The increase in night orders per assigned user is statistically significant."
            )

        st.caption(
            "Interpretation: free delivery increased night-order frequency, but did not "
            "produce a statistically significant conversion-rate improvement. "
            "Higher order frequency alone does not establish higher profitability."
        )

        st.divider()
        st.subheader("Weekly Experiment Trend")

        # Weekly trend uses the complete randomized assignment population.
        # Each week's orders are divided by the full assigned users in that group.
        weekly_night_orders = orders[
            orders["order_period"] == "Night"
        ][["customer_id", "created_at_ist"]].copy()

        weekly_night_orders["created_at_ist"] = pd.to_datetime(
            weekly_night_orders["created_at_ist"], errors="coerce"
        )
        weekly_night_orders["week_start"] = (
            weekly_night_orders["created_at_ist"].dt.normalize()
            - pd.to_timedelta(
                weekly_night_orders["created_at_ist"].dt.dayofweek, unit="D"
            )
        )

        weekly_night_orders = weekly_night_orders.merge(
            experiment[["customer_id", "experiment_group"]].drop_duplicates(
                subset=["customer_id"]
            ),
            on="customer_id",
            how="inner"
        )

        weekly_counts = (
            weekly_night_orders.groupby(
                ["week_start", "experiment_group"], as_index=False
            )
            .size()
            .rename(columns={"size": "night_orders"})
        )

        assigned_counts = (
            experiment.groupby("experiment_group")["customer_id"]
            .nunique()
            .to_dict()
        )

        weekly_counts["assigned_users"] = weekly_counts[
            "experiment_group"
        ].map(assigned_counts)

        weekly_counts["night_orders_per_assigned_user"] = (
            weekly_counts["night_orders"] / weekly_counts["assigned_users"]
        )

        if not weekly_counts.empty:
            weekly_counts["week_label"] = weekly_counts[
                "week_start"
            ].dt.strftime("%d %b %Y")

            weekly_fig = px.line(
                weekly_counts.sort_values("week_start"),
                x="week_label",
                y="night_orders_per_assigned_user",
                color="experiment_group",
                markers=True,
                title="Weekly Night Orders per Assigned User",
                labels={
                    "week_label": "Week starting",
                    "night_orders_per_assigned_user": "Night orders / assigned user",
                    "experiment_group": "Experiment group"
                },
                color_discrete_map={
                    "control": "#60A5FA",
                    "free_delivery": "#A78BFA"
                }
            )
            st.plotly_chart(
                chart_style(weekly_fig, 420),
                use_container_width=True
            )

            st.dataframe(
                weekly_counts[
                    [
                        "week_label",
                        "experiment_group",
                        "assigned_users",
                        "night_orders",
                        "night_orders_per_assigned_user"
                    ]
                ].round(4),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Weekly experiment trend is unavailable for the current data.")


# =====================================================
# DOWNLOAD CENTER
# =====================================================

# Build the city summary here as well because Download Center is rendered
# for every dashboard section, while the Overview chart block runs only on Overview.
download_city_delivered = (
    filtered.groupby("city", as_index=False)
    .agg(delivered_gmv=("gmv", "sum"))
)

download_city_refunds = (
    filtered_refunds.groupby("original_city", as_index=False)
    .agg(refund_gmv=("gmv", "sum"))
    .rename(columns={"original_city": "city"})
)

city_data = download_city_delivered.merge(
    download_city_refunds,
    on="city",
    how="left"
)
city_data["refund_gmv"] = city_data["refund_gmv"].fillna(0)
city_data["net_gmv"] = city_data["delivered_gmv"] + city_data["refund_gmv"]


st.divider()

section_title(
    "📄 Download Center",
    "Export filtered business analysis for further reporting."
)

d1, d2, d3 = st.columns(3)

d1.download_button(
    "⬇ Download Orders",
    filtered.to_csv(index=False).encode("utf-8"),
    "ziptto_orders.csv",
    "text/csv",
    use_container_width=True
)

d2.download_button(
    "⬇ Download Refunds",
    filtered_refunds.to_csv(index=False).encode("utf-8"),
    "ziptto_refunds.csv",
    "text/csv",
    use_container_width=True
)

d3.download_button(
    "⬇ Download Net GMV",
    city_data.to_csv(index=False).encode("utf-8"),
    "ziptto_net_gmv.csv",
    "text/csv",
    use_container_width=True
)




# =====================================================
# FLOATING ASK THE DATA CHAT
# =====================================================

if "chat_open" not in st.session_state:
    st.session_state.chat_open = False
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

def answer_business_question(question):
    q = question.lower()

    # City-wise night contribution, including allocated fixed night-store cost.
    night_data = orders[orders["order_period"] == "Night"].copy()
    if not night_data.empty:
        mc = night_data.merge(
            rider_cost, left_on="order_hour", right_on="hour", how="left"
        )
        mc["variable_contribution"] = (
            (mc["gmv"] - mc["discount"]) * 0.22
            + mc["delivery_fee"] - 7.0 - mc["rider_cost_per_order"]
        )
        night_store_counts = (
            stores[stores["night_enabled"] == 1].groupby("city").size().to_dict()
        )
        city_margin = mc.groupby("city").agg(
            orders=("order_id", "count"),
            variable=("variable_contribution", "sum")
        ).reset_index()
        city_margin["fixed_cost"] = (
            city_margin["city"].map(night_store_counts).fillna(0) * 57 * 2300
        )
        city_margin["margin_per_order"] = (
            city_margin["variable"] - city_margin["fixed_cost"]
        ) / city_margin["orders"]
    else:
        city_margin = pd.DataFrame()

    if any(k in q for k in ["ceo", "summarize", "summary", "business performance"]):
        night_count = int((orders["order_period"] == "Night").sum())
        total_count = len(orders)
        city_line = ""
        if not city_margin.empty:
            worst = city_margin.sort_values("margin_per_order").iloc[0]
            best = city_margin.sort_values("margin_per_order").iloc[-1]
            city_line = (
                f"Night profitability ranges from {worst['city']} "
                f"(₹{worst['margin_per_order']:.2f}/order) to "
                f"{best['city']} (₹{best['margin_per_order']:.2f}/order). "
            )
        return (
            f"Since launch, the dashboard contains {total_count:,} delivered orders, "
            f"including {night_count:,} night orders ({(night_count / total_count * 100) if total_count else 0:.2f}%). "
            f"Net GMV is ₹{orders['gmv'].sum() + refunds['gmv'].sum():,.0f} after refunds. "
            f"{city_line}The free-delivery test increased night orders per assigned user by "
            "14.85% (statistically significant), while the conversion-rate difference "
            "was not significant (p=0.3773). Variable contribution per night order was "
            "lower for treatment than control (₹37.26 vs ₹61.99). Recommendation: "
            "avoid a blanket rollout; test targeted offers and monitor contribution."
        )

    if any(k in q for k in ["worst night", "night profitability", "night margin", "city.*margin"]):
        if city_margin.empty:
            return "Night profitability data is not available."
        rows = city_margin.sort_values("margin_per_order")
        details = "; ".join(
            f"{r.city}: ₹{r.margin_per_order:.2f}/order"
            for r in rows.itertuples()
        )
        return f"Night contribution margin per order by city: {details}. The weakest city is {rows.iloc[0]['city']}; the strongest is {rows.iloc[-1]['city']}. These figures include allocated night-store fixed cost."

    if "free" in q or "experiment" in q or "treatment" in q or "control" in q or "lift" in q:
        return (
            "Free delivery increased night orders per assigned user by 14.85%. "
            "This increase was statistically significant (Welch p=1.66×10⁻¹⁰; "
            "95% bootstrap CI: 0.0671 to 0.1269 orders/user). Conversion improved "
            "by 0.35 percentage points, but that result was not significant "
            "(p=0.3773; 95% CI: −0.43 to +1.14 pp). Variable contribution per "
            "night order was ₹61.99 for control versus ₹37.26 for free delivery. "
            "Recommendation: do not roll out universally; target profitable segments."
        )

    if "refund" in q:
        total_refund = abs(refunds["gmv"].sum())
        return (
            f"Total refund GMV since launch is ₹{total_refund:,.0f}. "
            "The validated refund rates were 1.83% for Day and 2.73% for Night. "
            "Night refund rate is higher by 0.90 percentage points."
        )

    if "repeat" in q or "retention" in q:
        nco = night_data.groupby("customer_id").size()
        customers = len(nco)
        repeat = int((nco >= 2).sum())
        rate = repeat / customers * 100 if customers else 0
        return f"There are {customers:,} night customers. {repeat:,} placed at least two night orders, giving a repeat-customer rate of {rate:.2f}%."

    if "aov" in q or "average order" in q:
        vals = orders.groupby("order_period")["gmv"].mean()
        return "; ".join(f"{period} AOV: ₹{value:.2f}" for period, value in vals.items()) + "."

    if "on-time" in q or "on time" in q or "delivery performance" in q:
        tmp = orders.copy()
        tmp["on_time_flag"] = tmp["delivered_minutes"] <= tmp["promised_minutes"]
        rates = tmp.groupby("order_period")["on_time_flag"].mean() * 100
        return "; ".join(f"{period} on-time delivery: {value:.2f}%" for period, value in rates.items()) + "."

    if "gmv" in q or "revenue" in q or "highest city" in q:
        gd = orders.groupby("city")["gmv"].sum().sort_values(ascending=False)
        return "Delivered GMV by city: " + "; ".join(
            f"{city}: ₹{value:,.0f}" for city, value in gd.items()
        ) + f". Highest delivered GMV is in {gd.index[0]}."

    if "order" in q or "volume" in q:
        total = len(orders)
        n = int((orders["order_period"] == "Night").sum())
        d = total - n
        return f"Total delivered orders: {total:,}. Night orders: {n:,}. Day orders: {d:,}. Night share: {n/total*100:.2f}%."

    if "continue" in q or "recommend" in q or "should we" in q or "profitable" in q:
        return (
            "My recommendation is a conditional, targeted continuation rather than a "
            "blanket free-delivery rollout. The offer lifted night-order frequency by "
            "14.85%, but contribution per night order was lower in the treatment group "
            "(₹37.26 vs ₹61.99). Prioritize segments and cities where incremental orders "
            "can cover variable and fixed costs, then monitor contribution and refunds."
        )

    return (
        "I can help with night profitability by city, free-delivery experiment, "
        "refunds, repeat customers, AOV, on-time delivery, GMV and order volume. "
        "Try: “Which city has the worst night profitability?”"
    )

# Floating launcher stays at the bottom-right. Clicking it opens/closes the compact panel.
with st.container(key="chat_toggle"):
    if st.button("💬", key="chat_launcher", help="Ask the data"):
        st.session_state.chat_open = not st.session_state.chat_open
        st.rerun()

if st.session_state.chat_open:
    with st.container(key="chat_panel"):
        title_col, refresh_col, close_col = st.columns([0.68, 0.16, 0.16])
        with title_col:
            st.markdown("### Ask the Data")
            st.markdown('<div class="chat-subtitle">Ziptto Night Owl business assistant</div>', unsafe_allow_html=True)
        with refresh_col:
            if st.button("↻", key="chat_refresh", help="Start a new conversation"):
                st.session_state.chat_messages = []
                st.rerun()
        with close_col:
            if st.button("×", key="chat_close", help="Close chat"):
                st.session_state.chat_open = False
                st.rerun()

        for role, message in st.session_state.chat_messages[-12:]:
            bubble_class = "chat-user-bubble" if role == "user" else "chat-ai-bubble"
            st.markdown(
                f'<div class="{bubble_class}">{html.escape(message)}</div>',
                unsafe_allow_html=True
            )

        # One integrated composer: Enter submits, and the send control sits
        # visually inside the same rounded input bar.
        with st.form(key="chat_message_form", clear_on_submit=True, border=False):
            input_col, send_col = st.columns([0.88, 0.12], vertical_alignment="center")
            with input_col:
                user_question = st.text_input(
                    "Message",
                    placeholder="Ask about profit, refunds, orders or experiments…",
                    label_visibility="collapsed",
                    key="chat_question",
                )
            with send_col:
                send_clicked = st.form_submit_button(
                    "➤", key="chat_send_inline", use_container_width=True
                )

        if send_clicked and user_question.strip():
            clean_question = user_question.strip()
            st.session_state.chat_messages.append(("user", clean_question))
            response = answer_business_question(clean_question)
            st.session_state.chat_messages.append(("assistant", response))
            st.rerun()



# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:15px;">
    <div style="font-size:15px;font-weight:700;color:#94A3B8;">
        ZIPTTO NIGHT OWL ANALYTICS
    </div>
    <div style="font-size:12px;color:#64748B;margin-top:6px;">
        Data Analytics · SQL · Python · Streamlit · 2026
    </div>
</div>
""", unsafe_allow_html=True)
