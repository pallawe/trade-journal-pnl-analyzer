"""Shared look & feel for Trade Journal Pro: CSS theme, cards, formatting, chart styling."""
import html

import streamlit as st

GREEN = "#22C55E"
RED = "#F43F5E"
BLUE = "#38BDF8"
AMBER = "#F59E0B"
GREY = "#64748B"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, .stApp { font-family: 'Inter', sans-serif; }
.stApp {
    background:
        radial-gradient(1100px 560px at 88% -8%, rgba(56,189,248,.10), transparent 60%),
        radial-gradient(900px 480px at -8% 0%, rgba(34,197,94,.09), transparent 55%),
        #0B1120;
    color: #E5E7EB;
}

/* hide Streamlit chrome */
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.6rem; padding-bottom: 4rem; max-width: 1280px; }

/* sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0F172A 0%, #0B1120 100%);
    border-right: 1px solid #1B2740;
}
.brand { display:flex; align-items:center; gap:12px; margin: 4px 0 14px; }
.brand-logo {
    width:40px; height:40px; border-radius:12px; display:flex; align-items:center; justify-content:center;
    font-size:20px; background: linear-gradient(135deg, #22C55E, #38BDF8);
    box-shadow: 0 6px 20px rgba(34,197,94,.30);
}
.brand-name { font-size:1.15rem; font-weight:800; letter-spacing:-.01em; color:#F8FAFC; line-height:1.1; }
.brand-tag { font-size:.72rem; color:#7C8DA9; }
.user-chip {
    display:flex; align-items:center; gap:10px; padding:10px 12px; margin-bottom:10px;
    border:1px solid #22304A; border-radius:12px; background:#111A2C;
}
.user-avatar {
    width:30px; height:30px; border-radius:50%; background:#1E3A5F; color:#BAE6FD;
    display:flex; align-items:center; justify-content:center; font-weight:700; font-size:.85rem;
}
.user-mail { font-size:.78rem; color:#B6C2D9; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.side-label { font-size:.68rem; letter-spacing:.12em; text-transform:uppercase; color:#5E6F8D; font-weight:700; margin:14px 0 6px; }

section[data-testid="stSidebar"] div[role="radiogroup"] { gap: 4px; }
section[data-testid="stSidebar"] div[role="radiogroup"] > label {
    padding: 10px 12px; border-radius: 10px; border: 1px solid transparent; transition: all .15s ease;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover { background:#14203A; }
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(90deg, rgba(34,197,94,.18), rgba(56,189,248,.08));
    border-color: rgba(34,197,94,.35);
}

/* hero */
.hero {
    border:1px solid #22304A; border-radius:20px; padding:26px 30px; margin-bottom:1.1rem;
    background: linear-gradient(135deg, rgba(34,197,94,.13), rgba(56,189,248,.10) 55%, rgba(17,26,44,.55));
}
.hero h1 { margin:0; padding:0; font-size:1.9rem; font-weight:800; letter-spacing:-.02em; color:#F8FAFC; }
.hero p { margin:.35rem 0 0; color:#9FB0CC; font-size:.97rem; }
.pill {
    display:inline-block; padding:3px 11px; border-radius:999px; font-size:.72rem; font-weight:600;
    background:rgba(34,197,94,.14); color:#4ADE80; border:1px solid rgba(34,197,94,.30); margin-bottom:10px;
}

/* KPI cards */
.kpi {
    position:relative; overflow:hidden; background: linear-gradient(180deg,#152036,#111A2C);
    border:1px solid #22304A; border-radius:16px; padding:18px 20px; min-height:112px;
    transition: transform .15s ease, border-color .15s ease;
}
.kpi:hover { transform: translateY(-2px); border-color:#2F4468; }
.kpi::before { content:""; position:absolute; left:0; top:0; height:3px; width:100%; background:#334155; }
.kpi.pos::before { background: linear-gradient(90deg,#22C55E,#4ADE80); }
.kpi.neg::before { background: linear-gradient(90deg,#F43F5E,#FB7185); }
.kpi.info::before { background: linear-gradient(90deg,#38BDF8,#818CF8); }
.kpi .label { font-size:.7rem; letter-spacing:.09em; text-transform:uppercase; color:#8A9BB8; font-weight:600; }
.kpi .value { font-size:1.7rem; font-weight:700; margin-top:8px; color:#F8FAFC; letter-spacing:-.01em; }
.kpi.pos .value { color:#4ADE80; }
.kpi.neg .value { color:#FB7185; }
.kpi .sub { font-size:.78rem; color:#7C8DA9; margin-top:3px; }
.gap { height: .7rem; }

/* section + chart titles */
.section { font-size:1.1rem; font-weight:700; margin:1.7rem 0 .15rem; color:#F1F5F9; }
.section-sub { color:#7C8DA9; font-size:.85rem; margin-bottom:.7rem; }
.card-title { font-size:.98rem; font-weight:700; color:#F1F5F9; }
.card-sub { font-size:.8rem; color:#7C8DA9; margin-bottom:.2rem; }

/* empty state */
.empty {
    text-align:center; padding:56px 20px; border:1px dashed #2A3A58; border-radius:20px; background:rgba(17,26,44,.55);
}
.empty .icon { font-size:2.4rem; }
.empty h3 { margin:.6rem 0 .2rem; color:#F8FAFC; }
.empty p { color:#8A9BB8; margin:0; }

/* containers, inputs, buttons, tables */
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 16px; border-color: #22304A; }
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, div[data-baseweb="textarea"] {
    background:#0F1829; border-color:#22304A; border-radius:10px;
}
label, [data-testid="stWidgetLabel"] p { color:#B6C2D9; font-weight:500; }
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
    border-radius:10px; font-weight:600; padding:.5rem 1.2rem; border:1px solid #2A3A58; background:#131C2E; color:#E5E7EB;
}
.stButton > button:hover, .stDownloadButton > button:hover { border-color:#4ADE80; color:#4ADE80; }
button[kind="primary"], button[kind="primaryFormSubmit"],
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
    background: linear-gradient(135deg,#16A34A,#22C55E) !important; color:#052E16 !important; border:none !important;
    box-shadow: 0 6px 18px rgba(34,197,94,.25);
}
button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover { filter: brightness(1.08); color:#052E16 !important; }
div[data-testid="stDataFrame"] { border:1px solid #22304A; border-radius:12px; overflow:hidden; }
.stTabs [data-baseweb="tab-list"] { gap:6px; }
hr { border-color:#1B2740; }
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def stretch(fn, *args, **kwargs):
    """Make a widget full-width on both old and new Streamlit versions."""
    try:
        return fn(*args, width="stretch", **kwargs)
    except Exception:
        return fn(*args, use_container_width=True, **kwargs)


def inr(x, signed=False, decimals=0):
    """Format a number in Indian rupee style, e.g. 1234567 -> ₹12,34,567."""
    x = float(x)
    neg = round(x, decimals) < 0
    s = f"{abs(x):.{decimals}f}"
    whole, _, frac = s.partition(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        whole = ",".join(parts + [tail])
    out = "₹" + whole + ("." + frac if frac else "")
    if neg:
        return "-" + out
    if signed and float(s) > 0:
        return "+" + out
    return out


def kpi(label, value, sub="", tone=""):
    """tone: 'pos' | 'neg' | 'info' | ''"""
    sub_html = f'<div class="sub">{html.escape(str(sub))}</div>' if sub else ""
    return (
        f'<div class="kpi {tone}"><div class="label">{html.escape(label)}</div>'
        f'<div class="value">{html.escape(str(value))}</div>{sub_html}</div>'
    )


def tone_of(x):
    return "pos" if x > 0 else "neg" if x < 0 else ""


def hero(title, subtitle, pill=""):
    pill_html = f'<span class="pill">{html.escape(pill)}</span><br>' if pill else ""
    st.markdown(
        f'<div class="hero">{pill_html}<h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div>',
        unsafe_allow_html=True,
    )


def section(title, sub=""):
    sub_html = f'<div class="section-sub">{html.escape(sub)}</div>' if sub else ""
    st.markdown(f'<div class="section">{html.escape(title)}</div>{sub_html}', unsafe_allow_html=True)


def gap():
    st.markdown('<div class="gap"></div>', unsafe_allow_html=True)


def empty_state(title, text, icon="📭"):
    st.markdown(
        f'<div class="empty"><div class="icon">{icon}</div><h3>{html.escape(title)}</h3>'
        f"<p>{html.escape(text)}</p></div>",
        unsafe_allow_html=True,
    )


def brand_html(tagline="Trading analytics"):
    return (
        '<div class="brand"><div class="brand-logo">📈</div><div>'
        f'<div class="brand-name">TradePro</div><div class="brand-tag">{html.escape(tagline)}</div>'
        "</div></div>"
    )


def user_chip(email):
    letter = html.escape((email or "?")[:1].upper())
    return (
        f'<div class="user-chip"><div class="user-avatar">{letter}</div>'
        f'<div class="user-mail">{html.escape(email or "")}</div></div>'
    )


def style_fig(fig, height=340, legend=False):
    """Apply the dark, transparent chart theme."""
    fig.update_layout(
        height=height,
        margin=dict(l=6, r=6, t=10, b=6),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#CBD5E1", family="Inter, sans-serif", size=12),
        showlegend=legend,
        hoverlabel=dict(bgcolor="#0F1829", bordercolor="#22304A", font=dict(color="#F8FAFC")),
    )
    fig.update_xaxes(gridcolor="rgba(148,163,184,.08)", zeroline=False, showline=False)
    fig.update_yaxes(gridcolor="rgba(148,163,184,.10)", zeroline=False, showline=False)
    return fig


def chart_card(title, sub, fig):
    with st.container(border=True):
        st.markdown(
            f'<div class="card-title">{html.escape(title)}</div><div class="card-sub">{html.escape(sub)}</div>',
            unsafe_allow_html=True,
        )
        stretch(st.plotly_chart, fig, config={"displayModeBar": False})