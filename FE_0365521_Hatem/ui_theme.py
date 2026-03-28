from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st


def apply_theme() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&display=swap');

        :root {
            --bg-main: #07111f;
            --bg-panel: rgba(11, 22, 41, 0.84);
            --border-soft: rgba(147, 175, 224, 0.16);
            --text-main: #f5f7ff;
            --text-soft: #b7c6e3;
        }

        .stApp {
            background:
                radial-gradient(circle at 18% 20%, rgba(68, 169, 255, 0.15), transparent 28%),
                radial-gradient(circle at 82% 10%, rgba(166, 148, 255, 0.15), transparent 22%),
                linear-gradient(180deg, #0c1730 0%, #07111f 45%, #060d18 100%);
            color: var(--text-main);
            font-family: 'Space Grotesk', sans-serif;
        }

        .stApp, .stMarkdown, .stText, .stCaption, .stMetric, .stTabs, .stButton, .stDataFrame, label {
            font-family: 'Space Grotesk', sans-serif !important;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        [data-testid="stToolbar"], #MainMenu, footer {
            visibility: hidden;
        }

        [data-testid="stSidebarCollapsedControl"] {
            display: none;
        }

        a[href^="#"] {
            display: none !important;
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(9, 18, 33, 0.98), rgba(8, 14, 25, 0.98));
            border-right: 1px solid var(--border-soft);
        }

        [data-testid="stSidebar"] * {
            color: var(--text-main);
        }

        [data-testid="stSidebar"] .stButton > button {
            background: linear-gradient(180deg, rgba(36, 58, 96, 1), rgba(22, 38, 68, 1));
            color: #f5f7ff;
            border: 1px solid rgba(189, 210, 255, 0.16);
            box-shadow: none;
        }

        [data-testid="stSidebar"] .stButton > button:hover {
            background: linear-gradient(180deg, rgba(46, 72, 118, 1), rgba(28, 47, 82, 1));
            color: #ffffff;
        }

        .block-container {
            max-width: 1240px;
            padding-top: 1.35rem;
            padding-bottom: 2rem;
        }

        .top-nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            padding: 1rem 1.2rem;
            margin-bottom: 1.1rem;
            border-radius: 24px;
            background: rgba(8, 16, 30, 0.78);
            border: 1px solid var(--border-soft);
            box-shadow: 0 22px 60px rgba(0, 0, 0, 0.25);
            backdrop-filter: blur(12px);
        }

        .brand-wrap {
            display: flex;
            align-items: center;
            gap: 0.9rem;
            font-size: 1.4rem;
            font-weight: 700;
        }

        .brand-badge {
            width: 58px;
            height: 58px;
            border-radius: 18px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: linear-gradient(180deg, rgba(36, 53, 84, 0.96), rgba(19, 31, 55, 0.96));
            border: 1px solid rgba(202, 220, 255, 0.1);
        }

        .nav-links {
            display: flex;
            gap: 1.8rem;
            color: var(--text-soft);
            font-size: 0.98rem;
        }

        .hero-shell {
            padding: 2.3rem 2.1rem;
            border-radius: 28px;
            background: linear-gradient(180deg, rgba(10, 22, 42, 0.88), rgba(8, 18, 33, 0.88));
            border: 1px solid var(--border-soft);
            box-shadow: 0 26px 80px rgba(0, 0, 0, 0.24);
        }

        .hero-kicker {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.45rem 0.85rem;
            border-radius: 999px;
            background: rgba(99, 214, 255, 0.1);
            border: 1px solid rgba(99, 214, 255, 0.24);
            color: #d7f6ff;
            font-size: 0.92rem;
        }

        .hero-title {
            margin: 1rem 0;
            font-size: clamp(2.9rem, 5vw, 4.9rem);
            line-height: 0.97;
            letter-spacing: -0.04em;
            color: var(--text-main);
        }

        .hero-copy {
            margin: 0;
            color: var(--text-soft);
            line-height: 1.85;
            font-size: 1.05rem;
            max-width: 700px;
        }

        .mini-note {
            padding: 1rem 1rem;
            border-radius: 22px;
            background: rgba(13, 24, 44, 0.82);
            border: 1px solid var(--border-soft);
            min-height: 100%;
        }

        .mini-note h4 {
            margin: 0 0 0.45rem 0;
            color: var(--text-main);
            font-size: 1rem;
        }

        .mini-note p {
            margin: 0;
            color: var(--text-soft);
            line-height: 1.7;
            font-size: 0.95rem;
        }

        .visual-shell {
            padding: 1.6rem;
            border-radius: 30px;
            background: linear-gradient(180deg, rgba(17, 30, 56, 0.95), rgba(12, 22, 40, 0.95));
            border: 1px solid var(--border-soft);
        }

        .visual-orbit {
            position: relative;
            min-height: 290px;
            border-radius: 28px;
            overflow: hidden;
            background:
                radial-gradient(circle at 50% 8%, rgba(99,214,255,0.12), transparent 33%),
                radial-gradient(circle at 28% 78%, rgba(166,148,255,0.18), transparent 26%),
                rgba(20, 31, 54, 0.88);
            border: 1px solid rgba(208, 224, 255, 0.08);
        }

        .visual-center {
            position: absolute;
            left: 50%;
            top: 52%;
            transform: translate(-50%, -50%);
            width: 122px;
            height: 122px;
            border-radius: 34px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 2.2rem;
            background: linear-gradient(180deg, rgba(44, 58, 88, 0.96), rgba(26, 37, 62, 0.96));
            border: 1px solid rgba(219, 231, 255, 0.09);
        }

        .orb {
            position: absolute;
            width: 74px;
            height: 74px;
            border-radius: 50%;
        }

        .orb.one { left: 12%; top: 18%; background: #14d4a1; }
        .orb.two { left: 23%; bottom: 18%; background: #b39dff; }
        .orb.three { right: 12%; top: 22%; background: #33c9ff; }
        .orb.four { right: 6%; bottom: 20%; background: #f6cb3d; }

        .orb::after {
            content: "";
            position: absolute;
            inset: 28px;
            border-radius: 50%;
            background: rgba(255,255,255,0.84);
        }

        .pill-grid {
            margin-top: 1rem;
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.9rem;
        }

        .pill {
            padding: 0.95rem 1rem;
            border-radius: 18px;
            background: rgba(18, 33, 60, 0.94);
            border: 1px solid rgba(189, 210, 255, 0.11);
            text-align: center;
            color: var(--text-main);
            font-weight: 600;
        }

        .page-intro {
            padding: 1.35rem 1.35rem 1.2rem 1.35rem;
            border-radius: 24px;
            margin-bottom: 1rem;
            background: rgba(10, 20, 38, 0.82);
            border: 1px solid var(--border-soft);
        }

        .db-chip {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            margin-top: 0.8rem;
            padding: 0.5rem 0.85rem;
            border-radius: 999px;
            background: rgba(52, 211, 153, 0.12);
            border: 1px solid rgba(52, 211, 153, 0.26);
            color: #d3ffe8;
            font-size: 0.92rem;
        }

        div[data-testid="stMetric"] {
            background: rgba(11, 24, 44, 0.84);
            border: 1px solid var(--border-soft);
            border-radius: 22px;
            padding: 1rem 1.1rem;
        }

        div[data-testid="stMetric"] label,
        div[data-testid="stMetric"] div {
            color: var(--text-main) !important;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 0.55rem;
            background: rgba(9, 18, 34, 0.58);
            border-radius: 16px;
            padding: 0.35rem;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 12px;
            color: var(--text-soft);
            height: 44px;
            padding: 0 1rem;
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(180deg, rgba(36, 58, 96, 1), rgba(22, 38, 68, 1));
            color: white !important;
        }

        .stButton > button, .stFormSubmitButton > button {
            border-radius: 14px;
            border: 1px solid rgba(198, 219, 255, 0.14);
            background: linear-gradient(180deg, #f7fbff, #dae6ff);
            color: #081121;
            font-weight: 700;
            min-height: 2.85rem;
            padding: 0 1rem;
            box-shadow: 0 12px 28px rgba(99, 214, 255, 0.16);
        }

        .stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
            background: linear-gradient(180deg, #7a1f2e, #541421);
            color: #fff4f6;
            border: 1px solid rgba(255, 183, 197, 0.18);
            box-shadow: 0 10px 24px rgba(122, 31, 46, 0.28);
        }

        .stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover {
            background: linear-gradient(180deg, #8a2435, #641726);
            color: #ffffff;
        }

        .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div,
        .stMultiSelect div[data-baseweb="select"] > div, .stNumberInput input {
            background: rgba(12, 23, 41, 0.92) !important;
            border: 1px solid rgba(184, 204, 244, 0.12) !important;
            color: var(--text-main) !important;
            border-radius: 14px !important;
        }

        div[data-testid="stDataFrame"] {
            background: rgba(10, 19, 35, 0.74);
            border: 1px solid var(--border-soft);
            border-radius: 20px;
            padding: 0.35rem;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(10, 20, 38, 0.78);
            border: 1px solid var(--border-soft);
            border-radius: 22px;
            padding: 0.85rem 1rem 1rem 1rem;
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.16);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_top_nav() -> None:
    st.markdown(
        """
        <div class="top-nav">
            <div class="brand-wrap">
                <div class="brand-badge">🎬</div>
                <div>MovieMRS</div>
            </div>
            <div class="nav-links">
                <span>About</span>
                <span>Features</span>
                <span>User Portal</span>
                <span>Admin Console</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_page_intro(title: str, description: str) -> None:
    st.markdown(
        f"""
        <div class="page-intro">
            <div class="hero-kicker">Workspace</div>
            <h1 style="margin:0.8rem 0 0.5rem 0; color:#f5f7ff; font-size:2.25rem;">{title}</h1>
            <p style="margin:0; color:#b7c6e3; line-height:1.8;">{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_db_chip(db_name: str) -> None:
    st.markdown(
        f"""
        <div class="db-chip">
            <span>●</span>
            <span>SQLite database connected: {db_name}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def themed_bar_chart(dataframe: pd.DataFrame, x: str, y: str, text_auto: bool | str = True):
    fig = px.bar(
        dataframe,
        x=x,
        y=y,
        text_auto=text_auto,
        template="plotly_dark",
        color_discrete_sequence=["#63d6ff"],
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#f5f7ff",
        margin=dict(l=20, r=20, t=30, b=20),
    )
    return fig
