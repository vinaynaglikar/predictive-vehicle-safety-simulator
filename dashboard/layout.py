"""
Autonomous Drive Lab — Neutral Graphite Theme & Sidebar Styling
Implements a calibrated, quiet-chrome instrument palette with 4px spacing rhythm,
tabular numerals, and restrained semantic color roles.
"""

import streamlit as st


def apply_custom_theme():
    """Injects neutral-graphite instrument styles and cleans Streamlit chrome."""
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 2.6rem !important;
            padding-bottom: 0.75rem !important;
            padding-left: 1rem !important;
            padding-right: 1rem !important;
            max-width: 1560px !important;
        }

        header[data-testid="stHeader"] {
            background: transparent !important;
            height: 2.2rem !important;
            pointer-events: none !important;
        }
        header[data-testid="stHeader"] button {
            pointer-events: auto !important;
        }
        .stDeployButton, #MainMenu, footer,
        div[data-testid="stDecoration"],
        div[data-testid="stStatusWidget"] {
            display: none !important;
        }

        .stApp {
            background-color: #0D0E11;
            color: #F1F3F6;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }

        section[data-testid="stSidebar"] {
            background-color: #14161B !important;
            border-right: 1px solid rgba(241, 243, 246, 0.08) !important;
        }
        section[data-testid="stSidebar"] * {
            color: #E5E7EB;
        }

        /* Crisp Scenario & Parameter Selectboxes */
        div[data-testid="stSelectbox"] label p {
            color: #9CA3AF !important;
            font-size: 12px !important;
            font-weight: 500 !important;
        }
        div[data-testid="stSelectbox"] > div > div {
            background-color: #14161B !important;
            border: 1px solid rgba(34, 211, 238, 0.35) !important;
            border-radius: 8px !important;
            color: #F1F3F6 !important;
            font-size: 13px !important;
        }
        div[data-testid="stSelectbox"] svg {
            fill: #22D3EE !important;
        }
        div[data-baseweb="popover"] ul {
            background-color: #14161B !important;
            border: 1px solid rgba(241, 243, 246, 0.14) !important;
        }
        div[data-baseweb="popover"] li {
            color: #F1F3F6 !important;
            font-size: 13px !important;
        }
        div[data-baseweb="popover"] li:hover {
            background-color: #20242C !important;
        }

        .stSlider > div > div > div > div {
            background-color: #22D3EE !important;
        }

        iframe {
            border: none !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(status: str, sim_time: float):
    """Compatibility helper rendering the Autonomous Drive Lab header."""
    st.markdown(
        f"""
        <div style="display:flex; justify-content:space-between; align-items:center; padding:10px 16px; background:#14161B; border:1px solid rgba(241,243,246,0.08); border-radius:12px; margin-bottom:12px;">
            <div>
                <div style="font-size:16px; font-weight:600; color:#F1F3F6;">Autonomous Drive Lab</div>
                <div style="font-size:12px; color:#9CA3AF;">3D ADAS Simulation Console</div>
            </div>
            <div style="display:flex; gap:8px; align-items:center; font-variant-numeric:tabular-nums;">
                <span style="padding:4px 10px; border-radius:6px; border:1px solid rgba(34,197,94,0.35); color:#22C55E; font-size:12px; font-weight:500;">{status}</span>
                <span style="padding:4px 10px; border-radius:6px; background:#1A1D24; border:1px solid rgba(241,243,246,0.08); color:#9CA3AF; font-size:12px;">{sim_time:05.1f} s</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
