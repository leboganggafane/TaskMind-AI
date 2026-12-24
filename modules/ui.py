
import html
import streamlit as st


def load_styles():
    st.markdown(
        """
        <style>
        @import url(
            'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap'
        );

        :root {
            --bg: #111318;
            --surface: #191c24;
            --raised: #20242e;
            --hover: #282d38;
            --border: #303541;
            --text: #edf0f6;
            --muted: #aab2c1;
            --teal: #52c7b0;
            --danger: #f17e88;
            --warning: #e9b96c;
        }

        html, body, [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            background: var(--bg) !important;
            color: var(--text) !important;
            font-family: 'DM Sans', sans-serif !important;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        .block-container {
            max-width: 1440px;
            padding-top: 2.2rem;
            padding-bottom: 3rem;
        }

        h1, h2, h3, h4, p, label {
            font-family: 'DM Sans', sans-serif !important;
        }

        h1, h2, h3, h4 {
            color: var(--text) !important;
        }

        p, li, label,
        [data-testid="stMarkdownContainer"],
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stText"],
        [data-testid="stWidgetLabel"] p {
            color: var(--text) !important;
        }

        [data-testid="stCaptionContainer"] p {
            color: var(--muted) !important;
        }

        /* SIDEBAR */

        [data-testid="stSidebar"],
        [data-testid="stSidebar"] > div:first-child {
            background: #171a22;
            border-right: 1px solid var(--border);
        }

        [data-testid="stSidebar"] hr {
            border-color: var(--border);
        }

        [data-testid="stSidebar"] [data-testid="stRadio"] label {
            background: transparent;
            border-radius: 8px;
            padding: 9px 12px;
            transition: background 0.2s ease;
        }

        [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
            background: var(--hover);
        }

        [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
            background: #263a3a;
            border: 1px solid #365e58;
        }

        .tm-brand {
            font-size: 24px;
            font-weight: 800;
            color: #f3f5fa;
            letter-spacing: -1px;
        }

        .tm-brand span {
            color: var(--teal);
        }

        /* PAGE HEADERS */

        .tm-page-header {
            margin-bottom: 30px;
        }

        .tm-eyebrow {
            color: var(--teal);
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1.7px;
            margin-bottom: 9px;
        }

        .tm-page-title {
            color: var(--text);
            font-size: 32px;
            font-weight: 700;
            letter-spacing: -1.2px;
            line-height: 1.2;
        }

        .tm-page-description {
            color: var(--muted);
            font-size: 14px;
            margin-top: 8px;
        }

        .tm-section-heading {
            color: var(--text);
            font-size: 18px;
            font-weight: 600;
            margin: 24px 0 14px 0;
        }

        /* METRIC CARDS */

        .tm-metric-card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 20px;
            min-height: 112px;
            transition: border-color 0.2s ease;
        }

        .tm-metric-card:hover {
            border-color: #53615f;
        }

        .tm-metric-label {
            color: var(--muted);
            font-size: 12px;
            font-weight: 500;
        }

        .tm-metric-value {
            color: var(--text);
            font-size: 29px;
            font-weight: 700;
            letter-spacing: -1px;
            margin-top: 9px;
        }

        /* BADGES */

        .tm-badge {
            display: inline-block;
            padding: 4px 9px;
            border-radius: 5px;
            font-size: 10px;
            font-weight: 700;
            margin: 3px 0;
        }

        .tm-badge-high {
            color: #ff9da5;
            background: #472a32;
        }

        .tm-badge-medium {
            color: #e9c17e;
            background: #443922;
        }

        .tm-badge-low {
            color: #80cdb9;
            background: #203d37;
        }

        .tm-badge-pending {
            color: #d1bd8b;
            background: #403925;
        }

        .tm-badge-completed {
            color: #7dd6bd;
            background: #203d37;
        }

        /* CONTAINERS */

        [data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--surface);
            border-color: var(--border) !important;
            border-radius: 12px;
        }

        [data-testid="stVerticalBlockBorderWrapper"] p,
        [data-testid="stVerticalBlockBorderWrapper"] label,
        [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] {
            color: var(--text) !important;
        }

        [data-testid="stExpander"] {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 10px;
        }

        [data-testid="stExpander"] summary {
            color: var(--text);
        }

        hr {
            border-color: var(--border) !important;
        }

        /* BUTTONS */

        .stButton > button,
        .stFormSubmitButton > button {
            border-radius: 8px;
            min-height: 39px;
            font-weight: 600;
            border: 1px solid var(--border);
            transition: all 0.2s ease;
        }

        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"] {
            background: var(--teal);
            border-color: var(--teal);
            color: #102321;
        }

        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover {
            background: #6ad6bf;
            border-color: #6ad6bf;
            color: #102321;
        }

        .stButton > button:not([kind="primary"]) {
            background: var(--raised);
            color: var(--text);
        }

        .stButton > button:not([kind="primary"]):hover {
            border-color: var(--teal);
            color: var(--teal);
        }

        /* INPUTS */

        [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea,
        [data-testid="stNumberInput"] input,
        [data-testid="stDateInput"] input {
            background: #151820 !important;
            color: var(--text) !important;
            border: 1px solid var(--border) !important;
            border-radius: 8px !important;
        }

        [data-testid="stTextInput"] input:focus,
        [data-testid="stTextArea"] textarea:focus {
            border-color: var(--teal) !important;
            box-shadow: 0 0 0 1px var(--teal) !important;
        }

        [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
            background: #151820 !important;
            color: var(--text) !important;
            border-color: var(--border) !important;
            border-radius: 8px !important;
        }

        [data-baseweb="popover"],
        [data-baseweb="menu"] {
            background: var(--raised) !important;
        }

        [data-baseweb="menu"] li {
            color: var(--text) !important;
        }

        /* CHECKBOXES */

        [data-testid="stCheckbox"] label p {
            color: var(--text) !important;
        }

        /* ASSISTANT CHAT */

        [data-testid="stChatMessage"] {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 12px;
            margin-bottom: 10px;
        }

        [data-testid="stChatMessage"] p,
        [data-testid="stChatMessage"] li,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
            color: var(--text) !important;
        }

        [data-testid="stChatInput"] textarea {
            background: var(--surface) !important;
            color: var(--text) !important;
            border: 1px solid var(--border) !important;
        }

        [data-testid="stChatInput"] textarea::placeholder {
            color: var(--muted) !important;
        }

        /* PROGRESS AND METRICS */

        [data-testid="stProgress"] > div {
            background: #292e38;
            border-radius: 20px;
        }

        [data-testid="stProgress"] > div > div {
            background: var(--teal);
            border-radius: 20px;
        }

        [data-testid="stMetric"] {
            background: var(--surface);
            border: 1px solid var(--border);
            padding: 14px;
            border-radius: 10px;
        }

        [data-testid="stMetricLabel"] {
            color: var(--muted) !important;
        }

        [data-testid="stMetricValue"] {
            color: var(--text) !important;
        }

        /* EMPTY STATES */

        .tm-empty {
            color: var(--muted);
            background: var(--surface);
            border: 1px dashed #414958;
            border-radius: 10px;
            padding: 22px;
            text-align: center;
            font-size: 13px;
        }

        a {
            color: var(--teal) !important;
        }

        ::-webkit-scrollbar {
            width: 8px;
        }

        ::-webkit-scrollbar-track {
            background: var(--bg);
        }

        ::-webkit-scrollbar-thumb {
            background: #3a414e;
            border-radius: 10px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_brand():
    st.sidebar.html(
        """
        <div class="tm-brand">
            TaskMind<span>.</span>
        </div>
        <div style="color:#aab2c1;font-size:12px;margin-top:4px;">
            Productivity workspace
        </div>
        """
    )


def render_page_header(title, description, eyebrow="WORKSPACE"):
    safe_title = html.escape(str(title))
    safe_description = html.escape(str(description))
    safe_eyebrow = html.escape(str(eyebrow))

    st.html(
        f"""
        <div class="tm-page-header">
            <div class="tm-eyebrow">{safe_eyebrow}</div>
            <div class="tm-page-title">{safe_title}</div>
            <div class="tm-page-description">{safe_description}</div>
        </div>
        """
    )


def render_metric_card(label, value, icon=""):
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))

    st.html(
        f"""
        <div class="tm-metric-card">
            <div class="tm-metric-label">{safe_label}</div>
            <div class="tm-metric-value">{safe_value}</div>
        </div>
        """
    )


def render_section_heading(title):
    safe_title = html.escape(str(title))

    st.html(
        f"""
        <div class="tm-section-heading">
            {safe_title}
        </div>
        """
    )


def render_badge(label, style="pending"):
    allowed_styles = {
        "high", "medium", "low", "pending", "completed"
    }

    if style not in allowed_styles:
        style = "pending"

    safe_label = html.escape(str(label))

    st.html(
        f"""
        <span class="tm-badge tm-badge-{style}">
            {safe_label}
        </span>
        """
    )
