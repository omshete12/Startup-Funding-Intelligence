import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# STARTUP FUNDING INTELLIGENCE
# Theme-adaptive, multi-section analytics dashboard
# ============================================================

st.set_page_config(
    page_title="Startup Funding Intelligence",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Use Streamlit theme variables wherever possible. This lets the
# surrounding interface follow the user's selected light/dark theme.
st.markdown(
    """
    <style>
      .block-container {padding-top: 1.6rem; padding-bottom: 2.5rem; max-width: 1500px;}
      [data-testid="stMetric"] {
          background: var(--secondary-background-color);
          border: 1px solid rgba(128,128,128,.22);
          padding: 14px 16px;
          border-radius: 13px;
      }
      [data-testid="stMetricLabel"] p {font-size: .86rem;}
      [data-testid="stMetricValue"] {font-size: 1.55rem;}
      div[data-testid="stVerticalBlock"] > div:has(> div > .section-anchor) {gap: .4rem;}
      .small-muted {color: var(--text-color); opacity: .68; font-size: .88rem;}
      .hero {
          padding: 1.2rem 1.4rem;
          border: 1px solid rgba(128,128,128,.25);
          border-radius: 16px;
          background: var(--secondary-background-color);
          margin-bottom: 1rem;
      }
      .hero h1 {margin: 0 0 .25rem 0; font-size: 2rem;}
      .hero p {margin: 0; opacity: .78;}
      hr {opacity: .25;}
    </style>
    """,
    unsafe_allow_html=True,
)

# Theme-aware Plotly template. Streamlit's configured base theme is used
# as the chart default; the data and calculations are theme-independent.
theme_base = st.get_option("theme.base")
PLOT_TEMPLATE = "plotly_dark" if theme_base == "dark" else "plotly_white"

CHART_CONFIG = {
    "displaylogo": False,
    "responsive": True,
    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
}

# ------------------------- Data loading -------------------------

@st.cache_data(show_spinner="Loading and preparing startup funding data...")
def load_data(file_path: str = "startup_funding_cleaned.csv") -> pd.DataFrame:
    data = pd.read_csv(file_path)

    # Resolve expected fields while allowing minor schema variations.
    aliases = {
        "funding_date": ["funding_date", "Date dd/mm/yyyy", "date"],
        "startup_name": ["startup_name_standardized", "Startup Name", "startup_name"],
        "industry": ["industry_standardized", "Industry Vertical", "industry"],
        "city": ["city", "City Location", "city_location"],
        "investors": ["investors", "Investors Name", "investor"],
        "investment_type": ["investment_type", "InvestmentnType", "investment_type_standardized"],
        "funding_amount": ["funding_amount_usd", "Amount in USD", "funding_amount"],
    }

    for target, candidates in aliases.items():
        if target not in data.columns:
            for candidate in candidates:
                if candidate in data.columns:
                    data[target] = data[candidate]
                    break
        if target not in data.columns:
            data[target] = pd.NA

    data["funding_date"] = pd.to_datetime(data["funding_date"], errors="coerce", dayfirst=True)
    data["year"] = data["funding_date"].dt.year
    data["month"] = data["funding_date"].dt.to_period("M").astype("string")
    data["funding_amount"] = (
        data["funding_amount"]
        .astype("string")
        .str.replace(",", "", regex=False)
        .str.replace("$", "", regex=False)
        .str.strip()
    )
    data["funding_amount"] = pd.to_numeric(data["funding_amount"], errors="coerce")
