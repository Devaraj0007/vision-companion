"""
Shared CSS styles and design tokens for Vision Companion UI.
"""

# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------
COLORS = {
    "primary": "#00D4AA",
    "primary_dark": "#008B8B",
    "bg": "#0E1117",
    "surface": "#1B1B2F",
    "surface_light": "#252540",
    "text": "#FAFAFA",
    "text_muted": "#8B8FA3",
    "success": "#00D4AA",
    "warning": "#FFB347",
    "error": "#FF6B6B",
    "border": "#2D2D4A",
}

# ---------------------------------------------------------------------------
# Global CSS injected once
# ---------------------------------------------------------------------------
GLOBAL_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Root overrides */
    html, body, [class*="css"] {
        font-family: 'Inter', system-ui, sans-serif !important;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #1B1B2F 0%, #252540 100%);
        border: 1px solid #2D2D4A;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 0.75rem;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0, 212, 170, 0.08);
    }
    .metric-card h3 {
        color: #8B8FA3;
        font-size: 0.8rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.35rem;
    }
    .metric-card .value {
        color: #FAFAFA;
        font-size: 1.8rem;
        font-weight: 700;
        line-height: 1.2;
    }
    .metric-card .sub {
        color: #8B8FA3;
        font-size: 0.78rem;
        margin-top: 0.25rem;
    }

    /* Feature nav cards */
    .feature-card {
        background: linear-gradient(135deg, #1B1B2F 0%, #252540 100%);
        border: 1px solid #2D2D4A;
        border-radius: 16px;
        padding: 2rem 1.5rem;
        text-align: center;
        cursor: pointer;
        transition: all 0.3s;
    }
    .feature-card:hover {
        border-color: #00D4AA;
        box-shadow: 0 0 20px rgba(0, 212, 170, 0.12);
        transform: translateY(-4px);
    }
    .feature-card .icon {
        font-size: 2.5rem;
        margin-bottom: 0.75rem;
    }
    .feature-card h4 {
        color: #FAFAFA;
        font-size: 1.05rem;
        font-weight: 600;
        margin-bottom: 0.4rem;
    }
    .feature-card p {
        color: #8B8FA3;
        font-size: 0.82rem;
        line-height: 1.45;
    }

    /* Status badge */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .status-loaded {
        background: rgba(0, 212, 170, 0.15);
        color: #00D4AA;
        border: 1px solid rgba(0, 212, 170, 0.3);
    }
    .status-not-loaded {
        background: rgba(255, 107, 107, 0.15);
        color: #FF6B6B;
        border: 1px solid rgba(255, 107, 107, 0.3);
    }

    /* Detection result card */
    .detection-result {
        background: #1B1B2F;
        border: 1px solid #2D2D4A;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.5rem;
    }
    .detection-result .det-class {
        color: #00D4AA;
        font-weight: 600;
        font-size: 0.95rem;
    }
    .detection-result .det-conf {
        color: #FFB347;
        font-size: 0.85rem;
    }

    /* Section header */
    .section-header {
        color: #FAFAFA;
        font-size: 1.4rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .section-sub {
        color: #8B8FA3;
        font-size: 0.88rem;
        margin-bottom: 1.5rem;
    }

    /* Sidebar customisation */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0E1117 0%, #151528 100%);
        border-right: 1px solid #2D2D4A;
    }
    section[data-testid="stSidebar"] .stRadio > label {
        font-size: 0.85rem;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Smooth scrollbar */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #0E1117; }
    ::-webkit-scrollbar-thumb { background: #2D2D4A; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #00D4AA; }

    /* History table */
    .history-row {
        background: #1B1B2F;
        border: 1px solid #2D2D4A;
        border-radius: 10px;
        padding: 0.85rem 1.1rem;
        margin-bottom: 0.5rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.5rem;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.2s !important;
    }

    /* Progress bar colour */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #008B8B, #00D4AA) !important;
    }
</style>
"""


def inject_styles():
    """Call once per page to inject global CSS."""
    import streamlit as st
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def metric_card(title: str, value: str, sub: str = "") -> str:
    """Return HTML for a metric card."""
    sub_html = f'<div class="sub">{sub}</div>' if sub else ""
    return f"""
    <div class="metric-card">
        <h3>{title}</h3>
        <div class="value">{value}</div>
        {sub_html}
    </div>
    """


def feature_card(icon: str, title: str, description: str) -> str:
    """Return HTML for a feature navigation card."""
    return f"""
    <div class="feature-card">
        <div class="icon">{icon}</div>
        <h4>{title}</h4>
        <p>{description}</p>
    </div>
    """


def status_badge(loaded: bool) -> str:
    """Return HTML for the model status badge."""
    if loaded:
        return '<span class="status-badge status-loaded">● Loaded</span>'
    return '<span class="status-badge status-not-loaded">● Not Loaded</span>'


def section_header(icon: str, title: str, subtitle: str = ""):
    """Render a styled section header."""
    import streamlit as st
    st.markdown(f'<div class="section-header">{icon} {title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-sub">{subtitle}</div>', unsafe_allow_html=True)
