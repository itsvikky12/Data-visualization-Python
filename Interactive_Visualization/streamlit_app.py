"""Unit 4 capstone: interactive business dashboard using Streamlit + Plotly."""

from __future__ import annotations

import os
from datetime import date, datetime

import numpy as np
import pandas as pd
import plotly.express as px
import requests
import streamlit as st

from business_data import make_sales_data, validate_sales_data


st.set_page_config(page_title="Sales Story Dashboard", page_icon="📊", layout="wide")
st.title("Sales Story Dashboard")
st.caption("Explore the sales pattern, compare regions, and inspect individual products.")


def configured_api_url() -> str | None:
    """Read a trusted read-only API URL from the environment or app secrets."""
    value = os.getenv("SALES_API_URL")
    if value:
        return value
    try:
        return st.secrets.get("SALES_API_URL")
    except Exception:
        # Local users may have no .streamlit/secrets.toml file.
        return None


@st.cache_data(ttl=60)
def load_api_sales(api_url: str) -> pd.DataFrame:
    response = requests.get(api_url, timeout=10)
    response.raise_for_status()
    payload = response.json()
    records = payload.get("data", payload) if isinstance(payload, dict) else payload
    if not isinstance(records, list):
        raise ValueError("The API must return a JSON list or an object with a 'data' list.")
    return validate_sales_data(pd.DataFrame(records))


api_url = configured_api_url()
uploaded_file = st.sidebar.file_uploader("Use your own sales CSV (optional)", type=["csv"])
if uploaded_file is not None:
    try:
        raw_sales = validate_sales_data(pd.read_csv(uploaded_file))
        source_name = f"uploaded file: {uploaded_file.name}"
    except (ValueError, pd.errors.ParserError) as error:
        st.error(f"Could not read that sales file: {error}")
        st.stop()
elif api_url:
    try:
        raw_sales = load_api_sales(api_url)
        source_name = "configured read-only API"
    except (requests.RequestException, ValueError) as error:
        st.warning(f"The configured API could not be read ({error}); using the demo data.")
        raw_sales = make_sales_data()
        source_name = "synthetic demo data"
else:
    raw_sales = make_sales_data()
    source_name = "synthetic demo data"

st.caption(f"Data source: {source_name}")

regions = sorted(raw_sales["region"].astype(str).unique())
categories = sorted(raw_sales["category"].astype(str).unique())
selected_regions = st.sidebar.multiselect("Regions", regions, default=regions)
selected_categories = st.sidebar.multiselect("Categories", categories, default=categories)
minimum_date = raw_sales["date"].min().date()
maximum_date = raw_sales["date"].max().date()
date_range = st.sidebar.date_input(
    "Date range",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date,
)
auto_refresh = st.sidebar.checkbox(
    "Live demo: add one sample sale every 10 seconds",
    value=False,
    disabled=uploaded_file is not None or source_name != "synthetic demo data",
)
refresh_rate = "10s" if auto_refresh else None

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = end_date = date_range


@st.fragment(run_every=refresh_rate)
def render_dashboard(frame: pd.DataFrame, demo_is_live: bool) -> None:
    data = frame.copy()

    if "live_events" not in st.session_state:
        st.session_state.live_events = []
    if demo_is_live:
        rng = np.random.default_rng()
        region = str(rng.choice(regions))
        category = str(rng.choice(categories))
        product = {
            "Electronics": "Headphones",
            "Home": "Coffee maker",
            "Clothing": "T-shirt",
        }.get(category, "New product")
        units = int(rng.integers(1, 8))
        revenue = round(units * float(rng.uniform(35, 240)), 2)
        st.session_state.live_events.append(
            {
                "date": pd.Timestamp.now(),
                "region": region,
                "category": category,
                "product": product,
                "units": units,
                "revenue": revenue,
                "profit": round(revenue * 0.27, 2),
            }
        )
        st.session_state.live_events = st.session_state.live_events[-100:]
        data = pd.concat([data, pd.DataFrame(st.session_state.live_events)], ignore_index=True)

    data = data[
        data["region"].astype(str).isin(selected_regions)
        & data["category"].astype(str).isin(selected_categories)
        & data["date"].dt.date.between(start_date, end_date)
    ]

    if data.empty:
        st.info("No rows match these filters. Select a region, category, or wider date range.")
        return

    revenue = data["revenue"].sum()
    profit = data["profit"].sum()
    units = data["units"].sum()
    margin = profit / revenue if revenue else 0

    metric_columns = st.columns(4)
    metric_columns[0].metric("Revenue", f"${revenue:,.0f}")
    metric_columns[1].metric("Profit", f"${profit:,.0f}")
    metric_columns[2].metric("Units sold", f"{units:,.0f}")
    metric_columns[3].metric("Profit margin", f"{margin:.1%}")

    daily = data.groupby("date", as_index=False)[["revenue", "profit"]].sum()
    region_totals = data.groupby("region", as_index=False)[["revenue", "profit"]].sum()

    trend_column, region_column = st.columns(2)
    trend_figure = px.line(
        daily,
        x="date",
        y="revenue",
        markers=True,
        title="Revenue over time",
        labels={"date": "Date", "revenue": "Revenue ($)"},
        template="plotly_white",
    )
    trend_figure.update_layout(yaxis_tickprefix="$", yaxis_tickformat=",")
    trend_column.plotly_chart(trend_figure, use_container_width=True)

    region_figure = px.bar(
        region_totals.sort_values("revenue", ascending=False),
        x="region",
        y="revenue",
        color="region",
        title="Revenue by region",
        labels={"region": "Region", "revenue": "Revenue ($)"},
        template="plotly_white",
    )
    region_figure.update_layout(showlegend=False, yaxis_tickprefix="$", yaxis_tickformat=",")
    region_column.plotly_chart(region_figure, use_container_width=True)

    category_figure = px.scatter(
        data,
        x="revenue",
        y="profit",
        color="category",
        size="units",
        hover_name="product",
        hover_data=["region", "date"],
        title="Revenue versus profit for each sales row",
        labels={"revenue": "Revenue ($)", "profit": "Profit ($)"},
        template="plotly_white",
    )
    st.plotly_chart(category_figure, use_container_width=True)

    top_category = data.groupby("category")["revenue"].sum().idxmax()
    top_region = data.groupby("region")["revenue"].sum().idxmax()
    st.subheader("What the filtered data says")
    st.write(
        f"**{top_category}** is the leading category, and **{top_region}** is the leading region "
        f"for the selected dates. The combined profit margin is **{margin:.1%}**. "
        "Use the region and date filters to see whether the pattern holds in each market."
    )

    st.download_button(
        "Download filtered rows as CSV",
        data.to_csv(index=False).encode("utf-8"),
        file_name="filtered_sales.csv",
        mime="text/csv",
    )
    if demo_is_live:
        st.caption(f"Last demo refresh: {datetime.now().strftime('%H:%M:%S')}")


render_dashboard(raw_sales, auto_refresh)
