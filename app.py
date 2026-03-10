import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import time
from database import initialize_database, engine
from services import ingest_event
from analytics import load_table, activation_rate, churn_rate
from sqlalchemy import text

st.set_page_config(
    page_title="Lifecycle Intelligence Platform",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

initialize_database()

# Force dark base theme for native widgets like dataframes
st._config.set_option("theme.base", "dark")
st._config.set_option("theme.backgroundColor", "#0d0818")
st._config.set_option("theme.secondaryBackgroundColor", "#1a1035")
st._config.set_option("theme.textColor", "#e2e8f0")
st._config.set_option("theme.primaryColor", "#7c3aed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@300;400;500&display=swap');

*, *::before, *::after { box-sizing: border-box; }

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse 80% 60% at 20% 0%,   rgba(124,58,237,0.45) 0%, transparent 60%),
        radial-gradient(ellipse 60% 50% at 80% 10%,  rgba(6,182,212,0.30) 0%,  transparent 55%),
        radial-gradient(ellipse 70% 60% at 50% 90%,  rgba(16,185,129,0.20) 0%, transparent 60%),
        radial-gradient(ellipse 90% 80% at 10% 60%,  rgba(99,102,241,0.25) 0%, transparent 65%),
        linear-gradient(135deg, #0d0818 0%, #100d24 40%, #080f1a 100%) !important;
    min-height: 100vh !important;
    font-family: 'Outfit', sans-serif !important;
    color: #e2e8f0 !important;
}

::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: rgba(255,255,255,0.02); }
::-webkit-scrollbar-thumb { background: rgba(139,92,246,0.4); border-radius: 4px; }

[data-testid="stSidebar"] {
    background: rgba(13,8,28,0.80) !important;
    backdrop-filter: blur(24px) !important;
    -webkit-backdrop-filter: blur(24px) !important;
    border-right: 1px solid rgba(139,92,246,0.18) !important;
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.5rem; }

.sb-brand {
    display: flex; align-items: center; gap: 12px;
    padding: 0.2rem 1.2rem 1.6rem;
    border-bottom: 1px solid rgba(255,255,255,0.06);
    margin-bottom: 1.5rem;
}
.sb-logo {
    width: 36px; height: 36px; flex-shrink: 0;
    background: linear-gradient(135deg, #7c3aed, #06b6d4);
    border-radius: 10px;
    box-shadow: 0 0 18px rgba(124,58,237,0.55), inset 0 1px 0 rgba(255,255,255,0.2);
    display: flex; align-items: center; justify-content: center;
    font-size: 18px; color: white;
}
.sb-name { font-size: 14px; font-weight: 700; letter-spacing: 0.04em; color: #f1f5f9; }
.sb-ver  { font-size: 10px; color: rgba(148,163,184,0.45); font-family: 'JetBrains Mono',monospace; margin-top: 1px; }
.sb-label {
    font-size: 9px; font-weight: 600; letter-spacing: 0.2em; text-transform: uppercase;
    color: rgba(148,163,184,0.35); padding: 0 1.2rem; margin-bottom: 0.5rem;
    font-family: 'JetBrains Mono',monospace;
}
[data-testid="stSidebar"] label {
    font-size: 11px !important; font-weight: 500 !important;
    color: rgba(148,163,184,0.65) !important; letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
}
[data-testid="stSidebar"] .stNumberInput input,
[data-testid="stSidebar"] .stSelectbox > div > div {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    color: #e2e8f0 !important; border-radius: 10px !important;
    font-family: 'JetBrains Mono',monospace !important; font-size: 13px !important;
}
[data-testid="stSidebar"] .stNumberInput input:focus,
[data-testid="stSidebar"] .stSelectbox > div > div:focus-within {
    border-color: rgba(139,92,246,0.6) !important;
    box-shadow: 0 0 0 3px rgba(139,92,246,0.15), 0 0 12px rgba(139,92,246,0.2) !important;
}
[data-testid="stSidebar"] .stButton > button {
    width: 100% !important;
    background: linear-gradient(135deg, rgba(124,58,237,0.88), rgba(6,182,212,0.88)) !important;
    color: #fff !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 10px !important; font-family: 'Outfit',sans-serif !important;
    font-weight: 700 !important; font-size: 12px !important;
    letter-spacing: 0.1em !important; text-transform: uppercase !important;
    padding: 0.7rem !important;
    box-shadow: 0 4px 20px rgba(124,58,237,0.4), inset 0 1px 0 rgba(255,255,255,0.2) !important;
    transition: all .2s !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 30px rgba(124,58,237,0.55), inset 0 1px 0 rgba(255,255,255,0.25) !important;
}
.sb-row { display:flex; justify-content:space-between; padding: 4px 1.2rem; }
.sb-key { font-size:9px; color:rgba(100,116,139,0.5); font-family:'JetBrains Mono',monospace; letter-spacing:.1em; }
.sb-on  { font-size:9px; color:#34d399; font-family:'JetBrains Mono',monospace; }
.sb-dim { font-size:9px; color:rgba(100,116,139,0.45); font-family:'JetBrains Mono',monospace; }

.page-header {
    display:flex; align-items:flex-end; justify-content:space-between;
    padding-bottom:1.6rem;
    border-bottom:1px solid rgba(255,255,255,0.06);
    margin-bottom:2rem;
}
.page-title {
    font-size:30px; font-weight:800; letter-spacing:-0.03em;
    background: linear-gradient(90deg, #fff 0%, #c4b5fd 50%, #67e8f9 100%);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
    background-clip:text; line-height:1.1;
}
.page-sub { font-size:11px; color:rgba(148,163,184,0.45); margin-top:5px; font-family:'JetBrains Mono',monospace; letter-spacing:.08em; }
.live-pill {
    display:inline-flex; align-items:center; gap:7px;
    background:rgba(52,211,153,0.08); border:1px solid rgba(52,211,153,0.25);
    backdrop-filter:blur(10px); color:#34d399; border-radius:999px; padding:6px 16px;
    font-size:10px; font-weight:600; letter-spacing:.15em; text-transform:uppercase;
    font-family:'JetBrains Mono',monospace;
}
.live-dot {
    width:7px; height:7px; background:#34d399; border-radius:50%;
    box-shadow:0 0 8px #34d399;
    animation:glow-pulse 2s ease-in-out infinite;
}
@keyframes glow-pulse {
    0%,100%{opacity:1;transform:scale(1);box-shadow:0 0 6px #34d399;}
    50%{opacity:.5;transform:scale(1.4);box-shadow:0 0 16px #34d399;}
}

.glass-card {
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(20px) saturate(160%);
    -webkit-backdrop-filter: blur(20px) saturate(160%);
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 18px; padding: 1.5rem 1.6rem;
    position: relative; overflow: hidden;
    transition: transform .25s, border-color .25s, box-shadow .25s;
    box-shadow: 0 4px 24px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.08);
}
.glass-card:hover {
    transform: translateY(-3px);
    border-color: rgba(255,255,255,0.18);
    box-shadow: 0 14px 40px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.12);
}
.glass-card::before {
    content:''; position:absolute; top:0; left:0; right:0; height:1px;
    background:linear-gradient(90deg,transparent,rgba(255,255,255,0.2),transparent);
}
.glass-card::after {
    content:''; position:absolute; top:0; left:0; right:0; height:3px;
    background:var(--ca, linear-gradient(90deg,#7c3aed,#06b6d4));
    border-radius:18px 18px 0 0;
}
.gc-label { font-size:9px; font-weight:600; letter-spacing:.22em; text-transform:uppercase; color:rgba(148,163,184,0.5); font-family:'JetBrains Mono',monospace; margin-bottom:.8rem; }
.gc-value { font-size:38px; font-weight:800; letter-spacing:-.04em; line-height:1; color:#f8fafc; }
.gc-unit  { font-size:15px; font-weight:400; color:rgba(148,163,184,0.55); margin-left:2px; }
.gc-sub   { font-size:10px; color:rgba(100,116,139,0.65); margin-top:.5rem; font-family:'JetBrains Mono',monospace; }
.gc-icon  { position:absolute; top:1.1rem; right:1.3rem; font-size:26px; opacity:.13; }
.gc-glow  { position:absolute; bottom:-30px; right:-20px; width:90px; height:90px; border-radius:50%; background:var(--cg,rgba(124,58,237,0.25)); filter:blur(28px); pointer-events:none; }

.sec-hdr { display:flex; align-items:center; gap:14px; margin-bottom:1.1rem; margin-top:2.2rem; }
.sec-title {
    font-size:15px; font-weight:700; letter-spacing:-.01em;
    background:linear-gradient(90deg,#e2e8f0,rgba(196,181,253,0.8));
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;
}
.sec-rule { flex:1; height:1px; background:rgba(255,255,255,0.06); }
.sec-badge {
    font-size:9px; font-weight:600; letter-spacing:.15em; text-transform:uppercase;
    color:rgba(167,139,250,0.9); font-family:'JetBrains Mono',monospace;
    background:rgba(124,58,237,0.12); border:1px solid rgba(124,58,237,0.25);
    border-radius:6px; padding:3px 9px; backdrop-filter:blur(8px);
}

.metric-strip {
    background:rgba(255,255,255,0.03);
    backdrop-filter:blur(16px);
    border:1px solid rgba(255,255,255,0.08);
    border-radius:14px; padding:1.2rem 1.6rem;
    display:flex; align-items:center; gap:1.4rem;
    box-shadow:0 2px 16px rgba(0,0,0,0.25),inset 0 1px 0 rgba(255,255,255,0.06);
    transition:border-color .2s,transform .2s;
}
.metric-strip:hover { border-color:rgba(255,255,255,0.14); transform:translateY(-2px); }
.metric-bar { width:3px; height:54px; border-radius:3px; flex-shrink:0; }
.metric-key { font-size:9px; font-weight:600; letter-spacing:.2em; text-transform:uppercase; color:rgba(148,163,184,0.4); font-family:'JetBrains Mono',monospace; margin-bottom:5px; }
.metric-val { font-size:28px; font-weight:800; color:#f8fafc; letter-spacing:-.02em; }
.metric-desc { font-size:10px; color:rgba(100,116,139,0.55); font-family:'JetBrains Mono',monospace; margin-top:3px; }

/* ── Dataframe wrapper ── */
[data-testid="stDataFrame"] {
    border-radius: 14px !important;
    overflow: hidden !important;
    border: 1px solid rgba(167,139,250,0.2) !important;
    box-shadow: 0 4px 32px rgba(0,0,0,0.45), 0 0 0 1px rgba(167,139,250,0.08) !important;
}
[data-testid="stDataFrame"] > div {
    background: rgba(22, 13, 46, 0.92) !important;
    backdrop-filter: blur(20px) !important;
    border-radius: 14px !important;
}
[data-testid="stDataFrame"] iframe {
    border-radius: 14px !important;
    background: transparent !important;
    color-scheme: dark !important;
}
/* Glide data editor internals */
.glideDataEditor canvas { border-radius: 14px !important; }

[data-testid="stTabs"] [role="tab"] {
    font-family:'Outfit',sans-serif !important; font-size:12px !important;
    font-weight:600 !important; letter-spacing:.08em !important;
    text-transform:uppercase !important; color:rgba(100,116,139,0.65) !important;
}
[data-testid="stTabs"] [aria-selected="true"] { color:#c4b5fd !important; }
[data-testid="stTabs"] [role="tablist"] { border-bottom:1px solid rgba(255,255,255,0.07) !important; }

.stDownloadButton > button {
    background:rgba(124,58,237,0.08) !important;
    border:1px solid rgba(124,58,237,0.28) !important;
    color:rgba(196,181,253,0.85) !important;
    border-radius:10px !important; font-family:'Outfit',sans-serif !important;
    font-size:11px !important; font-weight:600 !important;
    letter-spacing:.08em !important; text-transform:uppercase !important;
    transition:all .2s !important; backdrop-filter:blur(8px) !important;
}
.stDownloadButton > button:hover {
    background:rgba(124,58,237,0.2) !important;
    border-color:rgba(167,139,250,0.6) !important; color:#fff !important;
    box-shadow:0 4px 18px rgba(124,58,237,0.3) !important;
    transform:translateY(-1px) !important;
}
[data-testid="stAlert"] {
    border-radius:12px !important;
    background:rgba(255,255,255,0.04) !important;
    backdrop-filter:blur(12px) !important;
    border:1px solid rgba(255,255,255,0.1) !important;
}

#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stHeader"],[data-testid="stDecoration"],header {
    display:none !important; visibility:hidden !important; height:0 !important;
}
.block-container { padding:2rem 2.5rem !important; max-width:1440px !important; margin-top:0 !important; }
</style>
""", unsafe_allow_html=True)


# ── HELPERS ──
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="JetBrains Mono, monospace", size=11, color="rgba(148,163,184,0.6)"),
    margin=dict(l=0, r=0, t=10, b=0),
    xaxis=dict(gridcolor="rgba(255,255,255,0.04)", linecolor="rgba(255,255,255,0.07)",
               tickcolor="rgba(255,255,255,0.07)", tickfont=dict(color="rgba(100,116,139,0.6)")),
    yaxis=dict(gridcolor="rgba(255,255,255,0.04)", linecolor="rgba(255,255,255,0.07)",
               tickcolor="rgba(255,255,255,0.07)", tickfont=dict(color="rgba(100,116,139,0.6)")),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)",
                font=dict(color="rgba(148,163,184,0.7)")),
)

ACCENT = {
    "signup":     "#a78bfa",
    "activation": "#2dd4bf",
    "churn":      "#fb7185",
    "registered": "#fcd34d",
    "active":     "#2dd4bf",
    "churned":    "#fb7185",
}
ACCENT_RGBA = {
    "signup":     "rgba(167,139,250,0.15)",
    "activation": "rgba(45,212,191,0.15)",
    "churn":      "rgba(251,113,133,0.15)",
}

# Vibrant bar chart palette — gradient-like sequence
BAR_PALETTE   = ["#a78bfa", "#2dd4bf", "#fb7185", "#fcd34d", "#38bdf8", "#34d399"]
# Donut palette — rich jewel tones
DONUT_PALETTE = {
    "registered": "#fcd34d",
    "active":     "#2dd4bf",
    "churned":    "#fb7185",
}

def fmt_duration(s):
    if s is None: return "—"
    if s < 60:    return f"{int(s)}s"
    if s < 3600:  return f"{s/60:.1f}m"
    if s < 86400: return f"{s/3600:.1f}h"
    return f"{s/86400:.1f}d"

def get_analytics():
    with engine.connect() as conn:
        events_df = pd.read_sql("""
            SELECT date(event_time) AS day, event_type, COUNT(*) AS cnt
            FROM customer_events GROUP BY day, event_type ORDER BY day""", conn)
        status_df = pd.read_sql("""
            SELECT current_status, COUNT(*) AS cnt FROM customers GROUP BY current_status""", conn)
        ttact = pd.read_sql("""
            SELECT AVG((JULIANDAY(activation_date)-JULIANDAY(signup_date))*86400) AS v
            FROM lifecycle_summary WHERE activation_date IS NOT NULL AND signup_date IS NOT NULL""", conn).iloc[0,0]
        ttchurn = pd.read_sql("""
            SELECT AVG((JULIANDAY(churn_date)-JULIANDAY(activation_date))*86400) AS v
            FROM lifecycle_summary WHERE churn_date IS NOT NULL AND activation_date IS NOT NULL""", conn).iloc[0,0]
    return events_df, status_df, ttact, ttchurn


# ── LOAD DATA ──
customers  = load_table("customers")
events     = load_table("customer_events")
summary    = load_table("lifecycle_summary")
events_ts, status_dist, ttact, ttchurn = get_analytics()
act_rate       = activation_rate()
churn_rate_val = churn_rate()
retention      = round(100 - churn_rate_val, 2) if churn_rate_val else 100.0


# ── SIDEBAR ──
with st.sidebar:
    st.markdown("""
    <div class="sb-brand">
        <div class="sb-logo">◈</div>
        <div><div class="sb-name">Lifecycle Intel</div><div class="sb-ver">v2.0 · Enterprise</div></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sb-label">Event Ingestion</div>', unsafe_allow_html=True)
    customer_id = st.number_input("Customer ID", min_value=1, step=1, value=1)
    event_type  = st.selectbox("Event Type", ["signup", "activation", "churn"])
    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("◈  Record Event"):
        try:
            ingest_event(customer_id, event_type)
            st.success(f"✓ {event_type.capitalize()} recorded for #{customer_id}")
            time.sleep(0.4); st.rerun()
        except Exception as e:
            st.error(f"✗ {str(e)}")

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown('<div class="sb-label">System</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="sb-row"><span class="sb-key">DATABASE</span><span class="sb-on">● ONLINE</span></div>
    <div class="sb-row"><span class="sb-key">ENGINE</span><span class="sb-on">● SQLITE</span></div>
    <div class="sb-row"><span class="sb-key">UPDATED</span><span class="sb-dim">{datetime.utcnow().strftime('%H:%M UTC')}</span></div>
    """, unsafe_allow_html=True)


# ── HEADER ──
st.markdown(f"""
<div class="page-header">
    <div>
        <div class="page-title">Customer Lifecycle Intelligence</div>
        <div class="page-sub">// REAL-TIME BEHAVIORAL ANALYTICS · ENTERPRISE EDITION</div>
    </div>
    <div class="live-pill"><div class="live-dot"></div> Live</div>
</div>
""", unsafe_allow_html=True)


# ── KPI CARDS ──
c1,c2,c3,c4,c5 = st.columns(5)
kpis = [
    (c1,"Total Customers", len(customers), "", "Accounts in system","👤",
     "linear-gradient(135deg,#818cf8,#6366f1)","rgba(99,102,241,0.28)"),
    (c2,"Activation Rate",  act_rate,       "%","Signups → Active",  "⚡",
     "linear-gradient(135deg,#34d399,#059669)","rgba(52,211,153,0.28)"),
    (c3,"Churn Rate",  churn_rate_val,  "%","Active → Churned",  "📉",
     "linear-gradient(135deg,#f87171,#ef4444)","rgba(248,113,113,0.28)"),
    (c4,"Retention Rate",   retention,      "%","Non-churned active","🔒",
     "linear-gradient(135deg,#c4b5fd,#7c3aed)","rgba(124,58,237,0.28)"),
    (c5,"Total Events",     len(events),    "", "Tracked interactions","◈",
     "linear-gradient(135deg,#67e8f9,#06b6d4)","rgba(6,182,212,0.28)"),
]
for col,label,value,unit,sub,icon,grad,glow in kpis:
    with col:
        st.markdown(f"""
        <div class="glass-card" style="--ca:{grad};--cg:{glow}">
            <div class="gc-icon">{icon}</div>
            <div class="gc-label">{label}</div>
            <div class="gc-value">{value}<span class="gc-unit">{unit}</span></div>
            <div class="gc-sub">{sub}</div>
            <div class="gc-glow"></div>
        </div>""", unsafe_allow_html=True)


# ── CHARTS ──
st.markdown("""<div class="sec-hdr"><div class="sec-title">Lifecycle Funnel & Event Trends</div>
<div class="sec-rule"></div><div class="sec-badge">Analytics</div></div>""", unsafe_allow_html=True)

ch_left, ch_right = st.columns([1, 1.6])

with ch_left:
    ts   = len(summary)
    act  = summary["activation_date"].notna().sum()
    chu  = summary["churn_date"].notna().sum()
    ret  = act - chu
    fig_f = go.Figure(go.Funnel(
        y=["Signed Up","Activated","Retained","Churned"],
        x=[ts, act, ret, chu],
        textinfo="value+percent initial",
        marker=dict(color=["#a78bfa","#2dd4bf","#e879f9","#fb7185"],
                    line=dict(color="rgba(0,0,0,0)",width=0)),
        connector=dict(line=dict(color="rgba(255,255,255,0.05)",width=1)),
        textfont=dict(family="JetBrains Mono,monospace",size=11,color="#f8fafc"),
    ))
    fig_f.update_layout(**PLOTLY_LAYOUT, height=280)
    st.plotly_chart(fig_f, use_container_width=True, config={"displayModeBar":False})

with ch_right:
    if not events_ts.empty and "day" in events_ts.columns:
        fig_ts = go.Figure()
        for etype, color in ACCENT.items():
            if etype in ["signup","activation","churn"]:
                sub = events_ts[events_ts["event_type"]==etype]
                if not sub.empty:
                    fig_ts.add_trace(go.Scatter(
                        x=sub["day"], y=sub["cnt"], name=etype.capitalize(),
                        mode="lines+markers",
                        line=dict(color=color, width=2.5, shape="spline", smoothing=0.8),
                        marker=dict(size=6, color=color, line=dict(color="rgba(0,0,0,0.4)",width=1)),
                        fill="tozeroy",
                        fillcolor=ACCENT_RGBA.get(etype,"rgba(255,255,255,0.03)"),
                    ))
        fig_ts.update_layout(**PLOTLY_LAYOUT, height=280)
        fig_ts.update_layout(legend=dict(orientation="h",yanchor="bottom",y=1.02,xanchor="right",x=1,
                                         font=dict(color="rgba(148,163,184,0.7)",size=10)))
        st.plotly_chart(fig_ts, use_container_width=True, config={"displayModeBar":False})
    else:
        st.markdown("""<div style="height:280px;display:flex;align-items:center;justify-content:center;
            border:1px dashed rgba(255,255,255,0.07);border-radius:14px;
            color:rgba(100,116,139,0.45);font-family:'JetBrains Mono',monospace;font-size:12px;
            background:rgba(255,255,255,0.02);backdrop-filter:blur(8px);">
            No event data yet</div>""", unsafe_allow_html=True)


# ── METRIC STRIPS ──
m1,m2,m3 = st.columns(3)
strips = [
    (m1,"Avg Time to Activate", fmt_duration(ttact),   "From signup → first activation","linear-gradient(180deg,#818cf8,#6366f1)"),
    (m2,"Avg Time to Churn",    fmt_duration(ttchurn),  "From activation → churn event", "linear-gradient(180deg,#f87171,#ef4444)"),
    (m3,"Events per Customer",
        f"{len(events)/max(len(customers),1):.1f}" if len(customers) else "—",
        "Avg interactions tracked","linear-gradient(180deg,#34d399,#059669)"),
]
for col,label,val,desc,bar_grad in strips:
    with col:
        st.markdown(f"""
        <div class="metric-strip">
            <div class="metric-bar" style="background:{bar_grad};"></div>
            <div>
                <div class="metric-key">{label}</div>
                <div class="metric-val">{val}</div>
                <div class="metric-desc">{desc}</div>
            </div>
        </div>""", unsafe_allow_html=True)


# ── DATA TABLES ──
st.markdown("""<div class="sec-hdr"><div class="sec-title">Data Explorer</div>
<div class="sec-rule"></div><div class="sec-badge">Tables</div></div>""", unsafe_allow_html=True)

tab1,tab2,tab3 = st.tabs(["  Customers  ","  Event Log  ","  Lifecycle Summary  "])
DF_CFG = dict(hide_index=True, use_container_width=True, column_config={})

def fmt_df(df):
    d = df.copy(); d.columns=[c.upper().replace("_"," ") for c in d.columns]; return d

with tab1:
    if customers.empty:
        st.info("No customers yet.")
    else:
        st.dataframe(fmt_df(customers), **DF_CFG)

with tab2:
    if events.empty:
        st.info("No events yet.")
    else:
        st.dataframe(fmt_df(events), **DF_CFG)

with tab3:
    if summary.empty:
        st.info("No lifecycle data yet.")
    else:
        st.dataframe(fmt_df(summary), **DF_CFG)


# ── STATUS DISTRIBUTION ──
if not status_dist.empty:
    st.markdown("""<div class="sec-hdr"><div class="sec-title">Customer Status Distribution</div>
    <div class="sec-rule"></div><div class="sec-badge">Breakdown</div></div>""", unsafe_allow_html=True)

    bar_col, pie_col = st.columns([2,1])
    with bar_col:
        statuses = status_dist["current_status"].tolist()
        counts   = status_dist["cnt"].tolist()
        bar_colors = [DONUT_PALETTE.get(s, BAR_PALETTE[i % len(BAR_PALETTE)]) for i, s in enumerate(statuses)]
        fig_bar = go.Figure()
        for i, (label, count, color) in enumerate(zip(statuses, counts, bar_colors)):
            fig_bar.add_trace(go.Bar(
                x=[label.capitalize()], y=[count],
                name=label.capitalize(),
                marker=dict(
                    color=color,
                    opacity=0.92,
                    line=dict(width=0),
                ),
                text=[count], textposition="outside",
                textfont=dict(family="JetBrains Mono,monospace", size=14, color=color),
                width=0.5,
            ))
        fig_bar.update_layout(**PLOTLY_LAYOUT, height=240, bargap=0.35, barmode="group", showlegend=False)
        fig_bar.update_layout(xaxis=dict(gridcolor="rgba(0,0,0,0)", linecolor="rgba(255,255,255,0.05)",
                                          tickfont=dict(size=13, color="rgba(226,232,240,0.75)")))
        fig_bar.update_layout(yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False))
        st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar":False})

    with pie_col:
        donut_colors = [DONUT_PALETTE.get(s, BAR_PALETTE[i % len(BAR_PALETTE)])
                        for i, s in enumerate(status_dist["current_status"].tolist())]
        fig_pie = go.Figure(go.Pie(
            labels=status_dist["current_status"].str.capitalize(),
            values=status_dist["cnt"],
            hole=0.70,
            marker=dict(
                colors=donut_colors,
                line=dict(color="rgba(13,8,24,0.8)", width=3),
            ),
            textinfo="none",
            hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Share: %{percent}<extra></extra>",
        ))
        fig_pie.update_layout(**PLOTLY_LAYOUT, height=240, showlegend=True)
        fig_pie.update_layout(legend=dict(
            orientation="v", x=0.85, y=0.5,
            font=dict(size=11, color="rgba(226,232,240,0.8)"),
            bgcolor="rgba(0,0,0,0)",
        ))
        # Center annotation
        fig_pie.add_annotation(
            text=f"<b>{sum(status_dist['cnt'])}</b><br><span style='font-size:9px'>TOTAL</span>",
            x=0.5, y=0.5, showarrow=False, font=dict(size=18, color="#f8fafc"),
            xref="paper", yref="paper",
        )
        st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar":False})


# ── EXPORT ──
st.markdown("""<div class="sec-hdr"><div class="sec-title">Export Data</div>
<div class="sec-rule"></div><div class="sec-badge">Download</div></div>""", unsafe_allow_html=True)

ex1,ex2,ex3 = st.columns(3)
with ex1:
    st.download_button("↓  Lifecycle Summary (CSV)", data=summary.to_csv(index=False),
        file_name="lifecycle_summary.csv", mime="text/csv", use_container_width=True)
with ex2:
    st.download_button("↓  Event Log (CSV)", data=events.to_csv(index=False),
        file_name="event_log.csv", mime="text/csv", use_container_width=True)
with ex3:
    st.download_button("↓  Customers (CSV)", data=customers.to_csv(index=False),
        file_name="customers.csv", mime="text/csv", use_container_width=True)

st.markdown(f"""
<div style="margin-top:3rem;padding-top:1.4rem;border-top:1px solid rgba(255,255,255,0.05);
            display:flex;justify-content:space-between;align-items:center;">
    <div style="font-size:9px;color:rgba(51,65,85,0.7);font-family:'JetBrains Mono',monospace;letter-spacing:.12em;">
        LIFECYCLE INTELLIGENCE PLATFORM · ENTERPRISE EDITION
    </div>
    <div style="font-size:9px;color:rgba(51,65,85,0.7);font-family:'JetBrains Mono',monospace;letter-spacing:.08em;">
        SQLite · SQLAlchemy · Streamlit · Plotly
    </div>
</div>
""", unsafe_allow_html=True)