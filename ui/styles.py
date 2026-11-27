"""Custom Streamlit CSS styling for Automata Studio."""

import streamlit as st


CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --bg-navy: #090d1a;
    --bg-surface: #111827;
    --bg-elevated: #161f33;
    --border-subtle: rgba(99, 102, 241, 0.22);
    --border-strong: rgba(56, 189, 248, 0.45);
    --accent-purple: #8b5cf6;
    --accent-indigo: #6366f1;
    --accent-blue: #38bdf8;
    --accent-emerald: #10b981;
    --accent-amber: #f59e0b;
    --text-primary: #f8fafc;
    --text-secondary: #94a3b8;
}

@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}

.stApp {
    background:
        radial-gradient(circle at 15% 10%, rgba(99, 102, 241, 0.14), transparent 38%),
        radial-gradient(circle at 85% 15%, rgba(56, 189, 248, 0.10), transparent 36%),
        linear-gradient(180deg, #090d1a 0%, #0b1020 100%);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--text-primary);
}

code, pre, .mono {
    font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace !important;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1021 0%, #0e152b 100%);
    border-right: 1px solid rgba(99, 102, 241, 0.2);
}

[data-testid="stSidebar"] [data-testid="stRadio"] > div[role="radiogroup"] {
    gap: 0.35rem;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: rgba(17, 24, 39, 0.55);
    border: 1px solid rgba(148, 163, 184, 0.12);
    border-radius: 10px;
    padding: 0.5rem 0.75rem;
    transition: all 0.18s ease;
    cursor: pointer;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    border-color: rgba(56, 189, 248, 0.5);
    background: rgba(30, 41, 59, 0.7);
}

/* Main container spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1280px;
}

/* Hero Banner */
.studio-hero {
    background: linear-gradient(135deg, rgba(22, 31, 51, 0.94) 0%, rgba(17, 24, 39, 0.96) 60%, rgba(39, 29, 72, 0.92) 100%);
    border: 1px solid rgba(99, 102, 241, 0.35);
    border-radius: 18px;
    padding: 2rem 2.2rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 18px 42px rgba(2, 6, 23, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.06);
    animation: fadeInUp 0.35s ease-out;
}

.studio-hero-tag {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #38bdf8;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 999px;
    padding: 0.25rem 0.75rem;
    margin-bottom: 0.75rem;
}

.studio-hero h1 {
    font-size: 2.35rem;
    font-weight: 800;
    margin: 0 0 0.35rem 0;
    background: linear-gradient(90deg, #f8fafc 0%, #93c5fd 55%, #c4b5fd 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -0.02em;
}

.studio-hero-sub {
    font-size: 1.08rem;
    font-weight: 500;
    color: #cbd5e1;
    margin-bottom: 0.6rem;
}

.studio-hero-desc {
    font-size: 0.94rem;
    color: #94a3b8;
    line-height: 1.58;
    max-width: 820px;
    margin: 0;
}

/* Cards */
.studio-card {
    background: rgba(17, 24, 39, 0.86);
    border: 1px solid rgba(99, 102, 241, 0.24);
    border-radius: 14px;
    padding: 1.25rem 1.35rem;
    margin-bottom: 1rem;
    box-shadow: 0 10px 26px rgba(2, 6, 23, 0.35);
    transition: border-color 0.2s ease, transform 0.2s ease;
    animation: fadeInUp 0.28s ease-out;
}

.studio-card:hover {
    border-color: rgba(56, 189, 248, 0.42);
}

.studio-card h3, .studio-card h4 {
    margin-top: 0;
    color: #f8fafc;
}

/* Badges */
.badge {
    display: inline-block;
    padding: 0.18rem 0.62rem;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 600;
    letter-spacing: 0.02em;
}

.badge-blue {
    background: rgba(56, 189, 248, 0.14);
    color: #7dd3fc;
    border: 1px solid rgba(56, 189, 248, 0.35);
}

.badge-purple {
    background: rgba(139, 92, 246, 0.16);
    color: #c4b5fd;
    border: 1px solid rgba(139, 92, 246, 0.38);
}

.badge-green {
    background: rgba(16, 185, 129, 0.15);
    color: #6ee7b7;
    border: 1px solid rgba(16, 185, 129, 0.35);
}

.badge-amber {
    background: rgba(245, 158, 11, 0.15);
    color: #fcd34d;
    border: 1px solid rgba(245, 158, 11, 0.35);
}

/* Formula box */
.formula-box {
    background: rgba(9, 13, 26, 0.9);
    border: 1px solid rgba(99, 102, 241, 0.25);
    border-left: 4px solid #38bdf8;
    border-radius: 10px;
    padding: 0.75rem 1rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.88rem;
    color: #e2e8f0;
    margin: 0.65rem 0;
    overflow-x: auto;
}

/* Step Card */
.step-card {
    background: rgba(15, 23, 42, 0.88);
    border: 1px solid rgba(99, 102, 241, 0.24);
    border-radius: 14px;
    padding: 1.1rem 1.25rem;
    margin-bottom: 0.85rem;
}

.step-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 0.45rem;
}

.step-num {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: linear-gradient(135deg, #6366f1, #38bdf8);
    color: #ffffff;
    font-weight: 700;
    font-size: 0.85rem;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.step-title {
    font-size: 1.02rem;
    font-weight: 700;
    color: #f8fafc;
}

/* Metric tiles */
.metric-tile {
    background: rgba(17, 24, 39, 0.88);
    border: 1px solid rgba(99, 102, 241, 0.25);
    border-radius: 12px;
    padding: 0.85rem 1rem;
}

.metric-label {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #94a3b8;
    margin-bottom: 0.25rem;
}

.metric-value {
    font-size: 1.25rem;
    font-weight: 700;
    color: #f8fafc;
}

/* Graph container */
.graph-panel {
    background: #0d1324;
    border: 1px solid rgba(99, 102, 241, 0.28);
    border-radius: 14px;
    padding: 0.75rem;
    margin-bottom: 0.85rem;
}

/* Buttons */
.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    transition: all 0.18s ease;
}

.stDownloadButton > button {
    border-radius: 10px;
    font-weight: 600;
}

/* Sidebar brand */
.sidebar-brand {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.2), rgba(56, 189, 248, 0.12));
    border: 1px solid rgba(99, 102, 241, 0.32);
    border-radius: 14px;
    padding: 0.95rem 1rem;
    margin-bottom: 1rem;
}

.sidebar-brand-title {
    font-size: 1.15rem;
    font-weight: 800;
    color: #f8fafc;
    margin: 0;
}

.sidebar-brand-sub {
    font-size: 0.76rem;
    color: #94a3b8;
    margin-top: 0.2rem;
}
</style>
"""


def inject_styles() -> None:
    """Inject custom CSS into the current Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
