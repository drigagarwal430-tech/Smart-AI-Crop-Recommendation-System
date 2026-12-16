import streamlit as st


PRIMARY = "#14532D"
SECONDARY = "#22C55E"
BACKGROUND = "#F8FAF7"
SURFACE = "#FFFFFF"
TEXT = "#1F2937"
MUTED = "#6B7280"
LINE = "#E5E7E9"


def inject_theme(extra_css=""):
    st.markdown(
        f"""
        <style>
        :root {{
            --primary: {PRIMARY};
            --secondary: {SECONDARY};
            --background: {BACKGROUND};
            --surface: {SURFACE};
            --text: {TEXT};
            --muted: {MUTED};
            --line: {LINE};
        }}
        .stApp {{
            background: {BACKGROUND};
            color: {TEXT};
            font-family: "Segoe UI", "Inter", -apple-system, BlinkMacSystemFont, sans-serif;
        }}
        .block-container {{
            max-width: 1480px;
            padding: 2rem 2.25rem 3.5rem;
        }}
        #MainMenu, footer {{ visibility: hidden; }}
        h1, h2, h3 {{
            color: {TEXT} !important;
            letter-spacing: -0.025em;
        }}
        h1 {{ font-size: clamp(2rem, 3vw, 2.65rem) !important; }}
        h2 {{ font-size: 1.45rem !important; }}
        h3 {{ font-size: 1.12rem !important; }}
        [data-testid="stMarkdownContainer"] p {{
            color: {MUTED};
            line-height: 1.55;
        }}
        [data-testid="stSidebar"] {{
            background: {PRIMARY};
            border-right: 1px solid rgba(255,255,255,.08);
        }}
        [data-testid="stSidebar"] * {{
            color: #FFFFFF !important;
        }}
        [data-testid="stSidebar"] hr {{
            border-color: rgba(255,255,255,.14);
        }}
        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
            gap: .55rem;
        }}
        .side-nav-link {{
            align-items: center;
            border: 1px solid transparent;
            border-radius: 10px;
            display: flex;
            gap: .75rem;
            margin: .2rem 0;
            padding: .68rem .75rem;
            color: #ECF5EE !important;
            text-decoration: none !important;
        }}
        .side-nav-link:hover {{
            background: rgba(255,255,255,.10);
            border-color: rgba(255,255,255,.12);
        }}
        .side-nav-index {{
            color: #A8CBB3 !important;
            font-size: .72rem;
            font-weight: 800;
            letter-spacing: .08em;
        }}
        [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stForm"] {{
            background: {SURFACE};
            border: 1px solid {LINE};
            border-radius: 16px;
            box-shadow: 0 8px 24px rgba(31,41,55,.035);
        }}
        [data-testid="stForm"] {{
            padding: 1rem 1.1rem;
        }}
        [data-testid="stExpander"] {{
            border: 1px solid {LINE};
            border-radius: 14px;
            background: {SURFACE};
            overflow: hidden;
        }}
        [data-testid="stExpander"] summary {{
            font-weight: 700;
            color: {TEXT};
        }}
        .stButton > button,
        .stFormSubmitButton > button,
        [data-testid="stBaseButton-primary"],
        [data-testid="stBaseButton-secondary"] {{
            background: {PRIMARY};
            color: #FFFFFF !important;
            border: 1px solid {PRIMARY};
            border-radius: 10px;
            min-height: 2.75rem;
            padding: .65rem 1.1rem;
            font-weight: 700;
            box-shadow: 0 5px 14px rgba(20,83,45,.12);
        }}
        .stButton > button *,
        .stFormSubmitButton > button * {{
            color: #FFFFFF !important;
        }}
        .stButton > button:hover,
        .stFormSubmitButton > button:hover {{
            background: #1E6B3C;
            border-color: #1E6B3C;
            transform: translateY(-1px);
        }}
        .stTextInput input,
        .stNumberInput input,
        [data-testid="stTextInput"] input,
        [data-testid="stNumberInput"] input {{
            border-radius: 9px;
            border: 1px solid #D9DFDA;
            min-height: 2.65rem;
        }}
        [data-testid="stMetric"] {{
            background: {SURFACE};
            border: 1px solid {LINE};
            border-radius: 14px;
            padding: 16px;
            box-shadow: 0 5px 18px rgba(31,41,55,.035);
        }}
        [data-testid="stMetricLabel"] {{
            color: {MUTED};
            font-size: .86rem;
        }}
        [data-testid="stMetricValue"] {{
            color: {TEXT};
            font-size: 1.55rem;
        }}
        [data-testid="stDataFrame"] {{
            border: 1px solid {LINE};
            border-radius: 12px;
            overflow: hidden;
        }}
        [data-testid="stDataFrame"] th {{
            background: #F2F6F2 !important;
            color: {TEXT} !important;
        }}
        hr {{
            border-color: #E8ECE8;
            margin: 1.6rem 0;
        }}
        .sc-card {{
            background: {SURFACE};
            border: 1px solid {LINE};
            border-radius: 16px;
            padding: 18px 20px;
            box-shadow: 0 6px 22px rgba(31,41,55,.04);
        }}
        .sc-card-label {{
            color: {MUTED};
            font-size: .78rem;
            font-weight: 700;
            letter-spacing: .06em;
            text-transform: uppercase;
        }}
        .sc-card-value {{
            color: {TEXT};
            font-size: 1.65rem;
            font-weight: 800;
            margin-top: 5px;
        }}
        .sc-status {{
            display: inline-block;
            border-radius: 999px;
            padding: 5px 10px;
            font-size: .78rem;
            font-weight: 800;
        }}
        .sc-status-verified {{
            background: #DCFCE7;
            color: #166534;
        }}
        .sc-status-pending {{
            background: #FEF3C7;
            color: #92400E;
        }}
        .sc-status-inactive {{
            background: #F3F4F6;
            color: #4B5563;
        }}
        .sc-section-kicker {{
            color: {PRIMARY};
            font-size: .75rem;
            font-weight: 800;
            letter-spacing: .12em;
            text-transform: uppercase;
        }}
        @media (max-width: 760px) {{
            .block-container {{ padding: 1.1rem .8rem 2.5rem; }}
            [data-testid="stMetric"] {{ margin-bottom: .55rem; }}
        }}
        {extra_css}
        </style>
        """,
        unsafe_allow_html=True,
    )


def status_badge(status):
    css_status = status.lower()
    return (
        f'<span class="sc-status sc-status-{css_status}">'
        f'{status}</span>'
    )
