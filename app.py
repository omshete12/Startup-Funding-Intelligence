import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# STARTUP FUNDING INTELLIGENCE | Interactive analytics dashboard
# ============================================================

st.set_page_config(
    page_title="Startup Funding Intelligence",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Theme-adaptive styling: uses Streamlit's active theme variables.
st.markdown("""
<style>
.block-container {max-width: 1600px; padding-top: 1.4rem; padding-bottom: 3rem;}
[data-testid="stMetric"] {
    background: var(--secondary-background-color);
    border: 1px solid rgba(128,128,128,.22);
    border-radius: 15px; padding: 16px 17px;
}
[data-testid="stMetricLabel"] {font-size: .82rem;}
[data-testid="stMetricValue"] {font-size: 1.55rem; font-weight: 650;}
div[data-testid="stTabs"] button {font-weight: 600;}
.hero {
    padding: 1.45rem 1.6rem; border-radius: 18px;
    border: 1px solid rgba(128,128,128,.24);
    background: linear-gradient(115deg, var(--secondary-background-color), var(--background-color));
    margin-bottom: 1rem;
}
.hero h1 {font-size: 2.15rem; margin: 0 0 .3rem 0;}
.hero p {opacity: .72; margin: 0; font-size: 1rem;}
.eyebrow {text-transform: uppercase; letter-spacing: .12em; font-size: .72rem; opacity: .65; font-weight: 700;}
.insight {
    background: var(--secondary-background-color);
    border: 1px solid rgba(128,128,128,.2); border-radius: 13px;
    padding: 14px 16px; min-height: 95px;
}
.insight b {font-size: .9rem;}
.insight p {font-size: .86rem; opacity: .76; margin: .35rem 0 0 0;}
div[data-testid="stDataFrame"] {border: 1px solid rgba(128,128,128,.18); border-radius: 10px;}
</style>
""", unsafe_allow_html=True)

# Plotly does not always inherit the user's Streamlit menu theme.
# Give the user an explicit chart-theme control so chart backgrounds never
# unexpectedly remain white inside a dark dashboard.
ACCENT = "#18A999"
CHART_CONFIG = {
    "displaylogo": False,
    "responsive": True,
    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
}

# --------------------------- Helpers ---------------------------

def clean_text(value):
    """Repair common mojibake and escaped byte sequences without changing valid text."""
    if pd.isna(value):
        return pd.NA
    text = str(value).strip()
    if not text or text.lower() in {"nan", "none", "null", "unknown", "n/a"}:
        return pd.NA
    # Some CSV exports contain literal strings such as \\xc2\\xa0.
    if "\\x" in text:
        try:
            text = text.encode("utf-8").decode("unicode_escape")
            text = text.encode("latin1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    # Repair typical UTF-8 text decoded as Latin-1.
    if any(token in text for token in ("Ã", "Â", "â€")):
        try:
            text = text.encode("latin1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    return " ".join(text.replace("\xa0", " ").split())


def money(value, compact=False):
    if pd.isna(value):
        return "—"
    value = float(value)
    if compact:
        if abs(value) >= 1e9: return f"${value/1e9:,.2f}B"
        if abs(value) >= 1e6: return f"${value/1e6:,.2f}M"
        if abs(value) >= 1e3: return f"${value/1e3:,.1f}K"
    return f"${value:,.0f}"


def chart(fig, height=390):
    dark = st.session_state.get("chart_theme", "Dark") == "Dark"
    if dark:
        template = "plotly_dark"
        paper_bg = "#1E1E1E"
        plot_bg = "#1E1E1E"
        text_color = "#E8EAF0"
        grid_color = "rgba(220,225,235,.12)"
    else:
        template = "plotly_white"
        paper_bg = "#FFFFFF"
        plot_bg = "#FFFFFF"
        text_color = "#253047"
        grid_color = "rgba(40,55,80,.12)"

    fig.update_layout(
        template=template,
        paper_bgcolor=paper_bg,
        plot_bgcolor=plot_bg,
        font=dict(family="Inter, Arial, sans-serif", color=text_color),
        title_font=dict(size=16, color=text_color),
        height=height,
        margin=dict(l=16, r=20, t=62, b=18),
        hoverlabel=dict(namelength=-1, bgcolor=("#292D36" if dark else "#FFFFFF"),
                        font=dict(color=text_color)),
        legend_title_text="",
        colorway=["#21B6A8", "#64A5FA", "#F2B45B", "#A78BFA",
                  "#F17C83", "#55C3D7", "#91A99B", "#D49A70"],
    )
    fig.update_xaxes(
        showgrid=True, gridcolor=grid_color, zeroline=False,
        linecolor=grid_color, tickfont=dict(color=text_color),
        title_font=dict(color=text_color)
    )
    fig.update_yaxes(
        showgrid=False, zeroline=False, linecolor=grid_color,
        tickfont=dict(color=text_color), title_font=dict(color=text_color)
    )
    return fig


def show_chart(fig, height=390):
    st.plotly_chart(chart(fig, height), use_container_width=True,
                    config=CHART_CONFIG, theme=None)


def metric_row(items):
    cols = st.columns(len(items))
    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)


def filter_values(series):
    values = sorted(series.dropna().astype(str).unique().tolist(), key=str.casefold)
    return ["Not recorded"] + values if series.isna().any() else values


def apply_category_filter(frame, column, selected):
    if not selected:
        return frame.iloc[0:0].copy()
    include_missing = "Not recorded" in selected
    actual = [v for v in selected if v != "Not recorded"]
    mask = frame[column].astype("string").isin(actual)
    if include_missing:
        mask |= frame[column].isna()
    return frame[mask].copy()


def section_title(title, subtitle):
    st.markdown(f"### {title}")
    st.caption(subtitle)


# --------------------------- Load source ---------------------------

@st.cache_data(show_spinner="Preparing the cleaned funding dataset...")
def load_data(path="startup_funding_cleaned.csv"):
    raw = pd.read_csv(path)

    required = ["funding_date", "industry", "city", "location_type",
                "investors", "investment_type", "funding_amount_usd",
                "amount_is_lower_bound", "funding_year",
                "startup_name_standardized"]
    missing = [c for c in required if c not in raw.columns]
    if missing:
        raise ValueError("The cleaned CSV is missing expected columns: " + ", ".join(missing))

    data = raw.copy()
    text_cols = ["industry", "city", "location_type", "investors",
                 "investment_type", "startup_name_standardized", "SubVertical"]
    for col in text_cols:
        if col in data.columns:
            data[col] = data[col].map(clean_text).astype("string")

    data["funding_date"] = pd.to_datetime(data["funding_date"], errors="coerce")
    data["funding_year"] = pd.to_numeric(data["funding_year"], errors="coerce")
    data["funding_year"] = data["funding_year"].fillna(data["funding_date"].dt.year)
    data["funding_amount_usd"] = pd.to_numeric(data["funding_amount_usd"], errors="coerce")
    data["amount_is_lower_bound"] = (
        data["amount_is_lower_bound"].astype("string").str.lower()
        .isin(["true", "1", "yes"])
    )
    data["month"] = data["funding_date"].dt.to_period("M").astype("string")
    return data


try:
    df = load_data()
except Exception as exc:
    st.error(f"Dataset loading failed: {exc}")
    st.info("Keep `startup_funding_cleaned.csv` in the same repository folder as `app.py`.")
    st.stop()

if df.empty:
    st.error("The cleaned dataset contains no rows.")
    st.stop()

# --------------------------- Header ---------------------------

st.markdown("""
<div class="hero">
  <div class="eyebrow">India startup ecosystem · Historical funding data</div>
  <h1>🚀 Startup Funding Intelligence</h1>
  <p>Explore capital flows, investment behaviour, sector momentum and startup hubs
  through an interactive analytics workspace.</p>
</div>
""", unsafe_allow_html=True)

# --------------------------- Sidebar ---------------------------

st.sidebar.markdown("## 🚀 Funding Intelligence")
st.sidebar.caption("ANALYTICS WORKSPACE")
page = st.sidebar.radio(
    "Explore", ["Overview", "Funding Trends", "Industry Intelligence",
                "Geographic Intelligence", "Investment Analysis",
                "Startup Intelligence", "Data Explorer"],
    label_visibility="collapsed"
)
st.sidebar.divider()
st.sidebar.markdown("### Appearance")
st.sidebar.selectbox(
    "Chart theme",
    ["Dark", "Light"],
    index=0,
    key="chart_theme",
    help="Choose Dark when using Streamlit's dark appearance, or Light for its light appearance."
)
st.sidebar.divider()
st.sidebar.markdown("### Global filters")
st.sidebar.caption("Filters apply across all dashboard sections.")

years = sorted(df["funding_year"].dropna().astype(int).unique().tolist())
industries = filter_values(df["industry"])
cities = filter_values(df["city"])
types = filter_values(df["investment_type"])
locations = filter_values(df["location_type"])

selected_years = st.sidebar.multiselect("Funding year", years, default=years)
selected_industries = st.sidebar.multiselect(
    "Industry", industries, default=industries,
    help="Search by typing. 'Not recorded' includes missing industry values."
)
selected_cities = st.sidebar.multiselect("City", cities, default=cities)
selected_types = st.sidebar.multiselect("Investment type", types, default=types)
selected_locations = st.sidebar.multiselect("Location type", locations, default=locations)

include_lower = st.sidebar.toggle(
    "Include lower-bound funding amounts", value=True,
    help="Some source values represent minimum disclosed amounts, not exact deal values."
)
st.sidebar.divider()
if st.sidebar.button("↻ Reset filters", use_container_width=True):
    st.rerun()
st.sidebar.caption("Source: cleaned Indian startup funding dataset (2015–2020).")

# --------------------------- Correct filtering ---------------------------

view = df[df["funding_year"].isin(selected_years)].copy()
view = apply_category_filter(view, "industry", selected_industries)
view = apply_category_filter(view, "city", selected_cities)
view = apply_category_filter(view, "investment_type", selected_types)
view = apply_category_filter(view, "location_type", selected_locations)

# Lower-bound flag is respected in the funding metrics. Rows remain in record counts.
amount_rows = view[view["funding_amount_usd"].notna() & (view["funding_amount_usd"] > 0)].copy()
if not include_lower:
    amount_rows = amount_rows[~amount_rows["amount_is_lower_bound"]]

total_records = len(view)
disclosed_count = len(amount_rows)
funding_total = amount_rows["funding_amount_usd"].sum()
median_deal = amount_rows["funding_amount_usd"].median() if disclosed_count else None
avg_deal = amount_rows["funding_amount_usd"].mean() if disclosed_count else None
unique_startups = view["startup_name_standardized"].nunique(dropna=True)
disclosure_rate = disclosed_count / total_records * 100 if total_records else 0

if view.empty:
    st.warning("No records match these filters. Change a filter or reset the selections.")
    st.stop()

st.caption(
    f"**{total_records:,}** records in current view  ·  "
    f"**{disclosed_count:,}** usable disclosed amounts for funding metrics  ·  "
    f"**{unique_startups:,}** unique startups"
)
if not include_lower:
    st.info("Lower-bound amounts are excluded from monetary metrics. Their records remain in record counts.")

# --------------------------- Shared aggregations ---------------------------

yearly_records = (view.dropna(subset=["funding_year"])
    .groupby("funding_year").agg(records=("funding_year", "size"),
        startups=("startup_name_standardized", "nunique")).reset_index())
yearly_money = (amount_rows.dropna(subset=["funding_year"])
    .groupby("funding_year")["funding_amount_usd"].sum().reset_index())
yearly = yearly_records.merge(yearly_money, on="funding_year", how="left")
yearly["funding_amount_usd"] = yearly["funding_amount_usd"].fillna(0)
yearly["funding_millions"] = yearly["funding_amount_usd"] / 1e6
yearly["yoy_pct"] = yearly["funding_amount_usd"].pct_change() * 100

# ============================================================
# OVERVIEW
# ============================================================

if page == "Overview":
    section_title("Executive overview", "A snapshot of funding activity and disclosed capital under the current filters.")
    metric_row([
        ("Funding records", f"{total_records:,}", "All records matching the selected dimensions."),
        ("Disclosed amounts", f"{disclosed_count:,}", "Positive numeric amounts used in funding metrics."),
        ("Disclosed funding", money(funding_total, True), "Excludes missing, non-positive and optionally lower-bound amounts."),
        ("Unique startups", f"{unique_startups:,}", "Distinct standardised startup names."),
        ("Median disclosed deal", money(median_deal, True), "Median of usable disclosed funding amounts."),
    ])
    st.write("")
    left, right = st.columns([1.25, 1])
    with left:
        section_title("Funding activity", "Number of funding records and disclosed capital by year.")
        if not yearly.empty:
            fig = go.Figure()
            fig.add_trace(go.Bar(x=yearly["funding_year"], y=yearly["records"],
                                 name="Funding records", marker_color="#18A999"))
            fig.update_layout(title="Funding records by year",
                              xaxis_title="Funding year", yaxis_title="Records")
            show_chart(fig, 390)
    with right:
        if not yearly.empty:
            fig = px.area(yearly, x="funding_year", y="funding_millions",
                          markers=True, title="Disclosed funding trend",
                          labels={"funding_year": "Year", "funding_millions": "USD millions"})
            show_chart(fig, 390)

    left, right = st.columns(2)
    industry_counts = view["industry"].fillna("Not recorded").value_counts().head(10).rename_axis("Industry").reset_index(name="Records")
    city_counts = view["city"].fillna("Not recorded").value_counts().head(10).rename_axis("City").reset_index(name="Records")
    with left:
        fig = px.bar(industry_counts.sort_values("Records"), x="Records", y="Industry",
                     orientation="h", title="Most active industries",
                     color="Records", color_continuous_scale="Teal")
        fig.update_layout(coloraxis_showscale=False)
        show_chart(fig, 400)
    with right:
        fig = px.bar(city_counts.sort_values("Records"), x="Records", y="City",
                     orientation="h", title="Leading startup locations",
                     color="Records", color_continuous_scale="Blues")
        fig.update_layout(coloraxis_showscale=False)
        show_chart(fig, 400)

    st.markdown("### Signals from the selected data")
    insights = []
    if not industry_counts.empty:
        insights.append(("Leading industry", f"{industry_counts.iloc[0]['Industry']} accounts for the highest record count in this filtered view."))
    if not city_counts.empty:
        insights.append(("Leading city", f"{city_counts.iloc[0]['City']} has the most funding records in this filtered view."))
    if not amount_rows.empty:
        insights.append(("Largest recorded amount", f"The largest usable disclosed amount is {money(amount_rows['funding_amount_usd'].max(), True)}."))
    insights.append(("Disclosure rate", f"{disclosure_rate:.1f}% of records have a positive numeric amount included in the current funding metrics."))
    cols = st.columns(2)
    for i, (heading, body) in enumerate(insights):
        with cols[i % 2]:
            st.markdown(f'<div class="insight"><b>{heading}</b><p>{body}</p></div>', unsafe_allow_html=True)

    st.caption("Funding amounts marked as lower bounds are identified separately. Treat monetary totals as disclosed-value summaries, not complete market totals.")

# ============================================================
# FUNDING TRENDS
# ============================================================

elif page == "Funding Trends":
    section_title("Funding trends", "Explore yearly and monthly patterns in the records and disclosed amounts.")
    metric_row([
        ("Average disclosed deal", money(avg_deal, True), "Mean of eligible disclosed values."),
        ("Median disclosed deal", money(median_deal, True), "Median of eligible disclosed values."),
        ("Funding disclosure rate", f"{disclosure_rate:.1f}%", "Eligible disclosed amounts divided by records."),
    ])
    left, right = st.columns(2)
    with left:
        fig = px.line(yearly, x="funding_year", y="records", markers=True,
                      title="Funding records over time",
                      labels={"funding_year": "Year", "records": "Records"})
        show_chart(fig)
    with right:
        fig = px.bar(yearly, x="funding_year", y="funding_millions",
                     title="Disclosed funding by year",
                     labels={"funding_year": "Year", "funding_millions": "USD millions"},
                     color="funding_millions", color_continuous_scale="Teal")
        fig.update_layout(coloraxis_showscale=False)
        show_chart(fig)

    monthly = (amount_rows.dropna(subset=["funding_date"]).set_index("funding_date")
               .resample("MS")["funding_amount_usd"].sum().reset_index())
    if not monthly.empty:
        monthly["USD millions"] = monthly["funding_amount_usd"] / 1e6
        fig = px.area(monthly, x="funding_date", y="USD millions",
                      title="Monthly disclosed funding",
                      labels={"funding_date": "Month"})
        show_chart(fig, 430)

    yoy = yearly[["funding_year", "records", "funding_amount_usd", "yoy_pct"]].copy()
    yoy["funding_amount_usd"] = yoy["funding_amount_usd"].map(money)
    yoy["yoy_pct"] = yoy["yoy_pct"].map(lambda x: f"{x:.1f}%" if pd.notna(x) else "—")
    st.markdown("### Yearly performance")
    st.dataframe(yoy.rename(columns={"funding_year":"Year","records":"Funding records",
        "funding_amount_usd":"Disclosed funding","yoy_pct":"YoY funding change"}),
        use_container_width=True, hide_index=True)

# ============================================================
# INDUSTRY INTELLIGENCE
# ============================================================

elif page == "Industry Intelligence":
    section_title("Industry intelligence", "Compare sector activity, disclosed funding and startup participation.")
    ind = view.assign(industry_label=view["industry"].fillna("Not recorded"))
    ind_count = ind.groupby("industry_label").agg(
        records=("industry_label","size"),
        startups=("startup_name_standardized","nunique")).reset_index()
    ind_money = amount_rows.assign(industry_label=amount_rows["industry"].fillna("Not recorded")).groupby("industry_label")["funding_amount_usd"].sum().reset_index()
    ind = ind_count.merge(ind_money, on="industry_label", how="left").fillna({"funding_amount_usd":0})
    ind["funding_millions"] = ind["funding_amount_usd"]/1e6
    top_n = st.slider("Industries to compare", 5, min(30, max(5, len(ind))), min(15, max(5, len(ind))))
    left, right = st.columns(2)
    with left:
        top = ind.nlargest(top_n, "records").sort_values("records")
        fig = px.bar(top, x="records", y="industry_label", orientation="h",
                     title=f"Top {top_n} industries by records", color="records",
                     color_continuous_scale="Teal")
        fig.update_layout(coloraxis_showscale=False)
        show_chart(fig, 500)
    with right:
        top = ind.nlargest(top_n, "funding_amount_usd").sort_values("funding_amount_usd")
        fig = px.bar(top, x="funding_millions", y="industry_label", orientation="h",
                     title=f"Top {top_n} industries by disclosed funding",
                     labels={"funding_millions":"USD millions"},
                     color="funding_millions", color_continuous_scale="Blues")
        fig.update_layout(coloraxis_showscale=False)
        show_chart(fig, 500)
    fig = px.scatter(ind, x="records", y="funding_millions", size="startups",
                     hover_name="industry_label", title="Sector activity vs disclosed funding",
                     labels={"records":"Funding records","funding_millions":"USD millions","startups":"Unique startups"})
    show_chart(fig, 440)
    table = ind.sort_values("funding_amount_usd", ascending=False).copy()
    table["funding_amount_usd"] = table["funding_amount_usd"].map(money)
    st.dataframe(table.rename(columns={"industry_label":"Industry","records":"Records",
        "startups":"Unique startups","funding_amount_usd":"Disclosed funding"}),
        use_container_width=True, hide_index=True)

# ============================================================
# GEOGRAPHIC INTELLIGENCE
# ============================================================

elif page == "Geographic Intelligence":
    section_title("Geographic intelligence", "Compare startup hubs by funding activity and disclosed funding.")
    geo = view.assign(city_label=view["city"].fillna("Not recorded"))
    city_count = geo.groupby("city_label").agg(
        records=("city_label","size"),
        startups=("startup_name_standardized","nunique")).reset_index()
    city_money = amount_rows.assign(city_label=amount_rows["city"].fillna("Not recorded")).groupby("city_label")["funding_amount_usd"].sum().reset_index()
    geo = city_count.merge(city_money, on="city_label", how="left").fillna({"funding_amount_usd":0})
    geo["funding_millions"] = geo["funding_amount_usd"]/1e6
    left, right = st.columns(2)
    with left:
        top = geo.nlargest(15, "records").sort_values("records")
        fig = px.bar(top, x="records", y="city_label", orientation="h",
                     title="Top cities by funding records", color="records",
                     color_continuous_scale="Teal")
        fig.update_layout(coloraxis_showscale=False)
        show_chart(fig, 480)
    with right:
        top = geo.nlargest(15, "funding_amount_usd").sort_values("funding_amount_usd")
        fig = px.bar(top, x="funding_millions", y="city_label", orientation="h",
                     title="Top cities by disclosed funding",
                     labels={"funding_millions":"USD millions"},
                     color="funding_millions", color_continuous_scale="Blues")
        fig.update_layout(coloraxis_showscale=False)
        show_chart(fig, 480)
    fig = px.scatter(geo, x="records", y="funding_millions", size="startups",
                     hover_name="city_label", title="City ecosystem comparison",
                     labels={"records":"Funding records","funding_millions":"USD millions"})
    show_chart(fig, 440)
    loc = view["location_type"].fillna("Not recorded").value_counts().rename_axis("Location type").reset_index(name="Records")
    if not loc.empty:
        fig = px.pie(loc, names="Location type", values="Records", hole=.58,
                     title="Records by location type")
        show_chart(fig, 380)

# ============================================================
# INVESTMENT ANALYSIS
# ============================================================

elif page == "Investment Analysis":
    section_title("Investment analysis", "Understand the composition and disclosed value of investment categories.")
    inv_records = view.assign(type_label=view["investment_type"].fillna("Not recorded")).groupby("type_label").size().reset_index(name="records")
    inv_money = amount_rows.assign(type_label=amount_rows["investment_type"].fillna("Not recorded")).groupby("type_label")["funding_amount_usd"].sum().reset_index()
    inv = inv_records.merge(inv_money, on="type_label", how="left").fillna({"funding_amount_usd":0})
    inv["funding_millions"] = inv["funding_amount_usd"]/1e6
    left, right = st.columns(2)
    with left:
        fig = px.pie(inv, names="type_label", values="records", hole=.6,
                     title="Funding record mix by investment type")
        show_chart(fig, 440)
    with right:
        top = inv.nlargest(15, "funding_amount_usd").sort_values("funding_amount_usd")
        fig = px.bar(top, x="funding_millions", y="type_label", orientation="h",
                     title="Disclosed funding by investment type",
                     labels={"funding_millions":"USD millions"},
                     color="funding_millions", color_continuous_scale="Teal")
        fig.update_layout(coloraxis_showscale=False)
        show_chart(fig, 440)
    st.dataframe(inv.sort_values("funding_amount_usd", ascending=False).rename(columns={
        "type_label":"Investment type","records":"Funding records",
        "funding_amount_usd":"Disclosed funding (USD)"}),
        use_container_width=True, hide_index=True)

# ============================================================
# STARTUP INTELLIGENCE
# ============================================================

elif page == "Startup Intelligence":
    section_title("Startup intelligence", "Search and compare startups using disclosed funding records.")
    startup = (amount_rows.dropna(subset=["startup_name_standardized"])
        .groupby("startup_name_standardized")
        .agg(records=("startup_name_standardized","size"),
             total_funding=("funding_amount_usd","sum"),
             average_deal=("funding_amount_usd","mean"),
             largest_deal=("funding_amount_usd","max")).reset_index()
        .sort_values("total_funding", ascending=False))
    if startup.empty:
        st.info("No startup funding amounts are available under the current filters.")
    else:
        query = st.text_input("🔎 Find a startup", placeholder="Type a startup name...")
        options = startup["startup_name_standardized"].astype(str).tolist()
        matches = [name for name in options if query.casefold() in name.casefold()] if query else options
        if matches:
            selected_startup = st.selectbox("Select startup profile", matches)
            row = startup[startup["startup_name_standardized"].astype(str)==selected_startup].iloc[0]
            metric_row([
                ("Disclosed funding", money(row["total_funding"],True), "Sum of usable disclosed amounts."),
                ("Funding records", f"{int(row['records']):,}", "Records with usable disclosed amounts."),
                ("Average deal", money(row["average_deal"],True), "Mean disclosed amount."),
                ("Largest recorded deal", money(row["largest_deal"],True), "Largest disclosed amount in this dataset."),
            ])
            startup_rows = amount_rows[amount_rows["startup_name_standardized"].astype(str)==selected_startup].copy()
            fig = px.scatter(startup_rows, x="funding_date", y="funding_amount_usd",
                             size="funding_amount_usd", hover_data=["investment_type","city","investors"],
                             title=f"Recorded disclosed funding — {selected_startup}",
                             labels={"funding_date":"Funding date","funding_amount_usd":"Funding (USD)"})
            show_chart(fig, 390)
        else:
            st.warning("No startup matches that search.")
        top_n = st.slider("Top startups to display", 5, min(30,max(5,len(startup))), min(15,max(5,len(startup))))
        top = startup.head(top_n).sort_values("total_funding")
        fig = px.bar(top, x="total_funding", y="startup_name_standardized", orientation="h",
                     title=f"Top {top_n} startups by disclosed funding",
                     labels={"total_funding":"USD","startup_name_standardized":"Startup"},
                     color="total_funding", color_continuous_scale="Teal")
        fig.update_layout(coloraxis_showscale=False)
        show_chart(fig, max(430, top_n*27))
        st.dataframe(startup.head(100).rename(columns={
            "startup_name_standardized":"Startup","records":"Disclosed records",
            "total_funding":"Total disclosed funding (USD)",
            "average_deal":"Average deal (USD)","largest_deal":"Largest deal (USD)"}),
            use_container_width=True, hide_index=True)

# ============================================================
# DATA EXPLORER
# ============================================================

elif page == "Data Explorer":
    section_title("Data explorer", "Search, inspect and export the records currently selected by the global filters.")
    a,b,c = st.columns(3)
    a.metric("Rows in current view", f"{len(view):,}")
    b.metric("Missing funding amounts", f"{view['funding_amount_usd'].isna().sum():,}")
    c.metric("Lower-bound amount records", f"{int(view['amount_is_lower_bound'].sum()):,}")
    query = st.text_input("Search startup, industry, city, investor or investment type")
    explorer = view.copy()
    if query:
        cols = ["startup_name_standardized","industry","city","investors","investment_type"]
        mask = pd.Series(False,index=explorer.index)
        for col in cols:
            mask |= explorer[col].astype("string").str.contains(query,case=False,na=False)
        explorer = explorer[mask]
    display_cols = [c for c in ["funding_date","startup_name_standardized","industry",
        "SubVertical","city","location_type","investors","investment_type",
        "funding_amount_usd","amount_is_lower_bound"] if c in explorer.columns]
    st.dataframe(explorer[display_cols].rename(columns={
        "funding_date":"Funding date","startup_name_standardized":"Startup",
        "industry":"Industry","SubVertical":"Sub-vertical","city":"City",
        "location_type":"Location type","investors":"Investors",
        "investment_type":"Investment type","funding_amount_usd":"Funding amount (USD)",
        "amount_is_lower_bound":"Lower-bound amount"}),
        use_container_width=True, hide_index=True)
    st.download_button("⬇️ Download filtered records (CSV)",
        data=explorer.to_csv(index=False).encode("utf-8"),
        file_name="startup_funding_filtered.csv", mime="text/csv")

    st.markdown("### Dataset quality")
    quality = pd.DataFrame({
        "Column": df.columns,
        "Missing values": [int(df[c].isna().sum()) for c in df.columns],
        "Missing (%)": [round(df[c].isna().mean()*100,2) for c in df.columns],
        "Data type": [str(df[c].dtype) for c in df.columns],
    }).sort_values("Missing (%)",ascending=False)
    fig = px.bar(quality.head(12).sort_values("Missing (%)"), x="Missing (%)", y="Column",
                 orientation="h", title="Columns with the highest missing-value rates",
                 color="Missing (%)", color_continuous_scale="Sunset")
    fig.update_layout(coloraxis_showscale=False)
    show_chart(fig, 440)
    st.dataframe(quality,use_container_width=True,hide_index=True)

# --------------------------- Footer ---------------------------

st.divider()
st.caption(
    "Startup Funding Intelligence · Historical dataset analysis (2015–2020). "
    "Disclosed funding summaries exclude missing and non-positive amounts; lower-bound amounts "
    "can be included or excluded using the sidebar toggle. This is exploratory analysis, not a "
    "complete measure of the Indian startup funding market."
)
