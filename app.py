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

    for col in ["startup_name", "industry", "city", "investors", "investment_type"]:
        data[col] = data[col].astype("string").str.strip()
        data[col] = data[col].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA, "unknown": pd.NA})

    return data


def money(value, compact=False):
    if pd.isna(value):
        return "—"
    value = float(value)
    if compact:
        if abs(value) >= 1e9:
            return f"${value / 1e9:,.2f}B"
        if abs(value) >= 1e6:
            return f"${value / 1e6:,.2f}M"
        if abs(value) >= 1e3:
            return f"${value / 1e3:,.1f}K"
    return f"${value:,.0f}"


def empty_state(message):
    st.info(message)


def chart_layout(fig, height=390):
    fig.update_layout(
        template=PLOT_TEMPLATE,
        height=height,
        margin=dict(l=12, r=12, t=65, b=12),
        legend_title_text="",
        hoverlabel=dict(namelength=-1),
    )
    return fig


def section_heading(title, subtitle=None):
    st.subheader(title)
    if subtitle:
        st.caption(subtitle)


# ------------------------- Load data -------------------------

try:
    df = load_data()
except FileNotFoundError:
    st.error(
        "Could not find `startup_funding_cleaned.csv`. Place this file in the same "
        "GitHub repository folder as `app.py`, then run the app again."
    )
    st.stop()
except Exception as exc:
    st.error(f"Unable to load the dataset: {exc}")
    st.stop()

if df.empty:
    st.error("The cleaned dataset is empty.")
    st.stop()

# ------------------------- Sidebar / navigation -------------------------

st.sidebar.title("🚀 Funding Intelligence")
st.sidebar.caption("India startup ecosystem | 2015–2020 dataset")

pages = [
    "Executive Overview",
    "Funding Trends",
    "Industry Intelligence",
    "Geographic Intelligence",
    "Investment Analysis",
    "Startup Intelligence",
    "Data Explorer",
]
page = st.sidebar.radio("NAVIGATION", pages, label_visibility="visible")
st.sidebar.divider()
st.sidebar.subheader("Global Filters")

valid_years = sorted(df["year"].dropna().astype(int).unique().tolist())
valid_industries = sorted(df["industry"].dropna().astype(str).unique().tolist())
valid_cities = sorted(df["city"].dropna().astype(str).unique().tolist())
valid_types = sorted(df["investment_type"].dropna().astype(str).unique().tolist())

selected_years = st.sidebar.multiselect("Funding year", valid_years, default=valid_years)
selected_industries = st.sidebar.multiselect("Industry", valid_industries, default=valid_industries)
selected_cities = st.sidebar.multiselect("City", valid_cities, default=valid_cities)
selected_types = st.sidebar.multiselect("Investment type", valid_types, default=valid_types)

if st.sidebar.button("Reset all filters", use_container_width=True):
    st.rerun()

filtered = df[
    df["year"].isin(selected_years)
    & df["industry"].astype("string").isin(selected_industries)
    & df["city"].astype("string").isin(selected_cities)
    & df["investment_type"].astype("string").isin(selected_types)
].copy()

disclosed = filtered[filtered["funding_amount"].notna() & (filtered["funding_amount"] > 0)].copy()
total_records = len(filtered)
disclosed_records = len(disclosed)
total_funding = disclosed["funding_amount"].sum()
unique_startups = filtered["startup_name"].nunique(dropna=True)
avg_funding = disclosed["funding_amount"].mean() if disclosed_records else None
median_funding = disclosed["funding_amount"].median() if disclosed_records else None

# ------------------------- Header -------------------------

st.markdown(
    """
    <div class="hero">
      <h1>Startup Funding Intelligence</h1>
      <p>Explore India's startup funding landscape through interactive analytics,
      investment patterns and geographic insights.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption(
    f"Showing {total_records:,} records · {disclosed_records:,} records with disclosed positive funding · "
    f"{unique_startups:,} unique startups under the selected filters"
)

if filtered.empty:
    empty_state("No records match the selected filters. Adjust or reset the filters.")
    st.stop()

# ============================================================
# PAGE 1 — EXECUTIVE OVERVIEW
# ============================================================

if page == "Executive Overview":
    section_heading("Executive overview", "A high-level view of funding activity and disclosed investment.")

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Funding records", f"{total_records:,}")
    k2.metric("Disclosed records", f"{disclosed_records:,}")
    k3.metric("Disclosed funding", money(total_funding, True))
    k4.metric("Unique startups", f"{unique_startups:,}")
    k5.metric("Median disclosed deal", money(median_funding, True))

    st.divider()
    left, right = st.columns(2)

    with left:
        yearly = (
            filtered.dropna(subset=["year"])
            .groupby("year")
            .agg(records=("year", "size"), startups=("startup_name", "nunique"))
            .reset_index()
        )
        if not yearly.empty:
            fig = px.bar(yearly, x="year", y="records", color="records",
                         title="Funding records by year",
                         labels={"year": "Year", "records": "Funding records"})
            st.plotly_chart(chart_layout(fig), use_container_width=True, config=CHART_CONFIG)
        else:
            empty_state("No valid funding dates available for the yearly trend.")

    with right:
        yearly_funding = (
            disclosed.dropna(subset=["year"])
            .groupby("year", as_index=False)["funding_amount"].sum()
        )
        if not yearly_funding.empty:
            yearly_funding["funding_usd_m"] = yearly_funding["funding_amount"] / 1e6
            fig = px.area(yearly_funding, x="year", y="funding_usd_m",
                          title="Disclosed funding over time",
                          labels={"year": "Year", "funding_usd_m": "Funding (USD millions)"})
            st.plotly_chart(chart_layout(fig), use_container_width=True, config=CHART_CONFIG)
        else:
            empty_state("No disclosed funding amounts available.")

    left, right = st.columns(2)
    with left:
        top_industry = filtered["industry"].value_counts().head(10).rename_axis("industry").reset_index(name="records")
        if not top_industry.empty:
            fig = px.bar(top_industry.sort_values("records"), x="records", y="industry",
                         orientation="h", title="Top industries by funding records")
            st.plotly_chart(chart_layout(fig), use_container_width=True, config=CHART_CONFIG)
    with right:
        top_city = filtered["city"].value_counts().head(10).rename_axis("city").reset_index(name="records")
        if not top_city.empty:
            fig = px.bar(top_city.sort_values("records"), x="records", y="city",
                         orientation="h", title="Top cities by funding records")
            st.plotly_chart(chart_layout(fig), use_container_width=True, config=CHART_CONFIG)

    st.divider()
    section_heading("Quick observations")
    c1, c2, c3 = st.columns(3)
    if not disclosed.empty:
        largest = disclosed.loc[disclosed["funding_amount"].idxmax()]
        c1.metric("Largest disclosed record", money(largest["funding_amount"], True))
        c2.metric("Average disclosed deal", money(avg_funding, True))
    else:
        c1.metric("Largest disclosed record", "—")
        c2.metric("Average disclosed deal", "—")
    c3.metric("Funding disclosure rate", f"{(disclosed_records / total_records * 100):.1f}%" if total_records else "—")
    st.caption("Funding totals and deal-size statistics use only positive, numeric disclosed amounts. Undisclosed amounts are excluded, not treated as zero.")

# ============================================================
# PAGE 2 — FUNDING TRENDS
# ============================================================

elif page == "Funding Trends":
    section_heading("Funding trends", "Track changes in funding activity and disclosed investment over time.")

    yearly_records = (
        filtered.dropna(subset=["year"])
        .groupby("year", as_index=False)
        .agg(funding_records=("year", "size"), unique_startups=("startup_name", "nunique"))
    )
    yearly_amounts = (
        disclosed.dropna(subset=["year"])
        .groupby("year", as_index=False)["funding_amount"].sum()
    )
    yearly = yearly_records.merge(yearly_amounts, on="year", how="left")
    yearly["funding_amount"] = yearly["funding_amount"].fillna(0)
    yearly["funding_usd_m"] = yearly["funding_amount"] / 1e6
    yearly["yoy_growth_pct"] = yearly["funding_amount"].pct_change() * 100

    if not yearly.empty:
        a, b = st.columns(2)
        with a:
            fig = px.line(yearly, x="year", y="funding_records", markers=True,
                          title="Funding records by year")
            st.plotly_chart(chart_layout(fig), use_container_width=True, config=CHART_CONFIG)
        with b:
            fig = px.bar(yearly, x="year", y="funding_usd_m",
                         title="Disclosed funding by year",
                         labels={"funding_usd_m": "USD millions"})
            st.plotly_chart(chart_layout(fig), use_container_width=True, config=CHART_CONFIG)

        fig = px.line(yearly, x="year", y="unique_startups", markers=True,
                      title="Unique startups receiving funding by year")
        st.plotly_chart(chart_layout(fig), use_container_width=True, config=CHART_CONFIG)

        st.markdown("#### Year-over-year summary")
        show_yearly = yearly.copy()
        show_yearly["funding_amount"] = show_yearly["funding_amount"].map(lambda x: money(x))
        show_yearly["yoy_growth_pct"] = show_yearly["yoy_growth_pct"].map(lambda x: f"{x:.1f}%" if pd.notna(x) else "—")
        st.dataframe(show_yearly.rename(columns={
            "year": "Year", "funding_records": "Funding records",
            "unique_startups": "Unique startups", "funding_amount": "Disclosed funding",
            "yoy_growth_pct": "YoY funding growth"
        }), use_container_width=True, hide_index=True)
    else:
        empty_state("Valid funding dates are required to calculate time trends.")

    monthly = (
        disclosed.dropna(subset=["funding_date"])
        .set_index("funding_date")
        .resample("MS")["funding_amount"].sum()
        .reset_index()
    )
    if not monthly.empty:
        monthly["funding_usd_m"] = monthly["funding_amount"] / 1e6
        fig = px.line(monthly, x="funding_date", y="funding_usd_m", markers=True,
                      title="Monthly disclosed funding",
                      labels={"funding_date": "Month", "funding_usd_m": "USD millions"})
        st.plotly_chart(chart_layout(fig), use_container_width=True, config=CHART_CONFIG)

# ============================================================
# PAGE 3 — INDUSTRY INTELLIGENCE
# ============================================================

elif page == "Industry Intelligence":
    section_heading("Industry intelligence", "Compare funding activity and disclosed investment across sectors.")

    industry = (
        filtered.groupby("industry", dropna=True)
        .agg(funding_records=("industry", "size"),
             unique_startups=("startup_name", "nunique"))
        .reset_index()
    )
    industry_funding = disclosed.groupby("industry", dropna=True)["funding_amount"].sum().reset_index()
    industry = industry.merge(industry_funding, on="industry", how="left")
    industry["funding_amount"] = industry["funding_amount"].fillna(0)
    industry["funding_usd_m"] = industry["funding_amount"] / 1e6
    industry["average_deal"] = industry["funding_amount"] / industry["funding_records"].replace(0, pd.NA)

    left, right = st.columns(2)
    with left:
        top = industry.nlargest(15, "funding_records").sort_values("funding_records")
        if not top.empty:
            fig = px.bar(top, x="funding_records", y="industry", orientation="h",
                         title="Top industries by number of records")
            st.plotly_chart(chart_layout(fig, 500), use_container_width=True, config=CHART_CONFIG)
    with right:
        top = industry.nlargest(15, "funding_amount").sort_values("funding_amount")
        if not top.empty:
            fig = px.bar(top, x="funding_usd_m", y="industry", orientation="h",
                         title="Top industries by disclosed funding",
                         labels={"funding_usd_m": "USD millions"})
            st.plotly_chart(chart_layout(fig, 500), use_container_width=True, config=CHART_CONFIG)

    if not industry.empty:
        fig = px.scatter(industry, x="funding_records", y="funding_usd_m",
                         size="unique_startups", hover_name="industry",
                         title="Industry activity vs disclosed funding",
                         labels={"funding_records": "Funding records",
                                 "funding_usd_m": "Disclosed funding (USD millions)",
                                 "unique_startups": "Unique startups"})
        st.plotly_chart(chart_layout(fig, 460), use_container_width=True, config=CHART_CONFIG)

        table = industry.sort_values("funding_amount", ascending=False).copy()
        table["funding_amount"] = table["funding_amount"].map(money)
        table["average_deal"] = table["average_deal"].map(money)
        st.dataframe(table.rename(columns={
            "industry": "Industry", "funding_records": "Funding records",
            "unique_startups": "Unique startups", "funding_amount": "Disclosed funding",
            "average_deal": "Average disclosed deal"
        }), use_container_width=True, hide_index=True)

# ============================================================
# PAGE 4 — GEOGRAPHIC INTELLIGENCE
# ============================================================

elif page == "Geographic Intelligence":
    section_heading("Geographic intelligence", "Explore the geographic concentration of startup funding activity.")

    city = (
        filtered.groupby("city", dropna=True)
        .agg(funding_records=("city", "size"), unique_startups=("startup_name", "nunique"))
        .reset_index()
    )
    city_funding = disclosed.groupby("city", dropna=True)["funding_amount"].sum().reset_index()
    city = city.merge(city_funding, on="city", how="left")
    city["funding_amount"] = city["funding_amount"].fillna(0)
    city["funding_usd_m"] = city["funding_amount"] / 1e6

    left, right = st.columns(2)
    with left:
        top = city.nlargest(15, "funding_records").sort_values("funding_records")
        if not top.empty:
            fig = px.bar(top, x="funding_records", y="city", orientation="h",
                         title="Top cities by funding records")
            st.plotly_chart(chart_layout(fig, 500), use_container_width=True, config=CHART_CONFIG)
    with right:
        top = city.nlargest(15, "funding_amount").sort_values("funding_amount")
        if not top.empty:
            fig = px.bar(top, x="funding_usd_m", y="city", orientation="h",
                         title="Top cities by disclosed funding",
                         labels={"funding_usd_m": "USD millions"})
            st.plotly_chart(chart_layout(fig, 500), use_container_width=True, config=CHART_CONFIG)

    if not city.empty:
        fig = px.scatter(city, x="funding_records", y="funding_usd_m",
                         size="unique_startups", hover_name="city",
                         title="City funding activity vs disclosed funding",
                         labels={"funding_records": "Funding records",
                                 "funding_usd_m": "Disclosed funding (USD millions)"})
        st.plotly_chart(chart_layout(fig, 450), use_container_width=True, config=CHART_CONFIG)

        city_table = city.sort_values("funding_records", ascending=False).copy()
        city_table["funding_amount"] = city_table["funding_amount"].map(money)
        st.dataframe(city_table.rename(columns={
            "city": "City", "funding_records": "Funding records",
            "unique_startups": "Unique startups", "funding_amount": "Disclosed funding"
        }), use_container_width=True, hide_index=True)
    else:
        empty_state("City information is unavailable for the selected records.")

# ============================================================
# PAGE 5 — INVESTMENT ANALYSIS
# ============================================================

elif page == "Investment Analysis":
    section_heading("Investment analysis", "Understand the mix and scale of recorded investment types.")

    inv = (
        filtered.groupby("investment_type", dropna=True)
        .agg(funding_records=("investment_type", "size"))
        .reset_index()
    )
    inv_amount = disclosed.groupby("investment_type", dropna=True)["funding_amount"].sum().reset_index()
    inv = inv.merge(inv_amount, on="investment_type", how="left")
    inv["funding_amount"] = inv["funding_amount"].fillna(0)
    inv["funding_usd_m"] = inv["funding_amount"] / 1e6

    left, right = st.columns(2)
    with left:
        if not inv.empty:
            fig = px.pie(inv, names="investment_type", values="funding_records",
                         hole=.58, title="Share of funding records by investment type")
            st.plotly_chart(chart_layout(fig, 430), use_container_width=True, config=CHART_CONFIG)
    with right:
        top = inv.sort_values("funding_amount", ascending=False).head(15)
        if not top.empty:
            fig = px.bar(top.sort_values("funding_amount"), x="funding_usd_m",
                         y="investment_type", orientation="h",
                         title="Disclosed funding by investment type",
                         labels={"funding_usd_m": "USD millions"})
            st.plotly_chart(chart_layout(fig, 430), use_container_width=True, config=CHART_CONFIG)

    if not inv.empty:
        inv["funding_amount"] = inv["funding_amount"].map(money)
        st.dataframe(inv.rename(columns={
            "investment_type": "Investment type",
            "funding_records": "Funding records",
            "funding_amount": "Disclosed funding"
        }), use_container_width=True, hide_index=True)

# ============================================================
# PAGE 6 — STARTUP INTELLIGENCE
# ============================================================

elif page == "Startup Intelligence":
    section_heading("Startup intelligence", "Identify startups with the highest recorded disclosed funding.")

    startup = (
        disclosed.groupby("startup_name", dropna=True)
        .agg(funding_records=("startup_name", "size"),
             total_funding=("funding_amount", "sum"),
             average_deal=("funding_amount", "mean"),
             largest_deal=("funding_amount", "max"))
        .reset_index()
        .sort_values("total_funding", ascending=False)
    )

    if startup.empty:
        empty_state("No startup names with disclosed funding are available under these filters.")
    else:
        top_n = st.slider("Number of startups to display", 5, min(30, len(startup)), min(15, len(startup)))
        top = startup.head(top_n).copy()
        top["funding_usd_m"] = top["total_funding"] / 1e6

        fig = px.bar(top.sort_values("total_funding"), x="funding_usd_m", y="startup_name",
                     orientation="h", title=f"Top {top_n} startups by disclosed funding",
                     labels={"funding_usd_m": "Disclosed funding (USD millions)",
                             "startup_name": "Startup"})
        st.plotly_chart(chart_layout(fig, max(420, top_n * 28)), use_container_width=True, config=CHART_CONFIG)

        search = st.text_input("Search startup")
        options = startup["startup_name"].dropna().astype(str).tolist()
        if search:
            options = [name for name in options if search.lower() in name.lower()]

        if options:
            chosen = st.selectbox("Inspect a startup", options)
            record = startup[startup["startup_name"].astype(str) == chosen].iloc[0]
            a, b, c, d = st.columns(4)
            a.metric("Disclosed funding", money(record["total_funding"], True))
            b.metric("Funding records", f"{int(record['funding_records']):,}")
            c.metric("Average disclosed deal", money(record["average_deal"], True))
            d.metric("Largest disclosed deal", money(record["largest_deal"], True))
        else:
            st.info("No startup matches that search.")

        table = startup.copy()
        for col in ["total_funding", "average_deal", "largest_deal"]:
            table[col] = table[col].map(money)
        st.dataframe(table.rename(columns={
            "startup_name": "Startup", "funding_records": "Funding records",
            "total_funding": "Total disclosed funding",
            "average_deal": "Average deal", "largest_deal": "Largest disclosed deal"
        }), use_container_width=True, hide_index=True)

# ============================================================
# PAGE 7 — DATA EXPLORER
# ============================================================

elif page == "Data Explorer":
    section_heading("Data explorer", "Inspect, search and export the records selected by your global filters.")

    a, b, c = st.columns(3)
    a.metric("Rows in current view", f"{len(filtered):,}")
    b.metric("Columns in source data", f"{len(df.columns):,}")
    c.metric("Missing funding amounts", f"{filtered['funding_amount'].isna().sum():,}")

    search_term = st.text_input("Search across startup, industry, city and investor")
    explorer = filtered.copy()
    if search_term:
        search_cols = ["startup_name", "industry", "city", "investors", "investment_type"]
        mask = pd.Series(False, index=explorer.index)
        for col in search_cols:
            mask |= explorer[col].astype("string").str.contains(search_term, case=False, na=False)
        explorer = explorer[mask]

    preferred = [
        "funding_date", "startup_name", "industry", "city", "investors",
        "investment_type", "funding_amount"
    ]
    visible_cols = [col for col in preferred if col in explorer.columns]
    display = explorer[visible_cols].copy()
    display = display.rename(columns={
        "funding_date": "Funding date", "startup_name": "Startup",
        "industry": "Industry", "city": "City", "investors": "Investors",
        "investment_type": "Investment type", "funding_amount": "Funding amount (USD)"
    })
    st.dataframe(display, use_container_width=True, hide_index=True)

    csv_bytes = explorer.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download filtered records (CSV)",
        data=csv_bytes,
        file_name="startup_funding_filtered.csv",
        mime="text/csv",
    )

    st.divider()
    section_heading("Data quality snapshot")
    quality = pd.DataFrame({
        "Column": df.columns,
        "Missing values": [int(df[col].isna().sum()) for col in df.columns],
        "Missing (%)": [round(df[col].isna().mean() * 100, 2) for col in df.columns],
        "Data type": [str(df[col].dtype) for col in df.columns],
    }).sort_values("Missing (%)", ascending=False)
    st.dataframe(quality, use_container_width=True, hide_index=True)

# ------------------------- Footer -------------------------

st.divider()
st.caption(
    "Startup Funding Intelligence · Exploratory analysis of historical Indian startup funding records. "
    "Disclosed funding metrics exclude missing, non-numeric and non-positive amounts."
)
