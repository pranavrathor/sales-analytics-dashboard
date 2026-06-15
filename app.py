import streamlit as st
import pandas as pd
import numpy as np
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from etl import load_and_clean, compute_kpis, aggregate_monthly, \
                aggregate_by_region, aggregate_by_category, \
                aggregate_by_product, aggregate_by_salesperson

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide",
)

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    path = "data/raw/sales_data.csv"
    if not os.path.exists(path):
        # Auto-generate sample data if not present
        import subprocess
        subprocess.run(["python", "src/generate_data.py"])
    return load_and_clean(path)

df_full = load_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────
st.sidebar.title("🔧 Filters")

years      = sorted(df_full["year"].unique())
regions    = ["All"] + sorted(df_full["region"].unique())
categories = ["All"] + sorted(df_full["category"].unique())

sel_year     = st.sidebar.multiselect("Year", years, default=years)
sel_region   = st.sidebar.selectbox("Region", regions)
sel_category = st.sidebar.selectbox("Category", categories)

quarter_opts = ["All", "Q1", "Q2", "Q3", "Q4"]
sel_quarter  = st.sidebar.selectbox("Quarter", quarter_opts)

st.sidebar.divider()
st.sidebar.markdown("**Built by Pranav Rathore**")
st.sidebar.markdown("[GitHub](https://github.com/pranavr) · [LinkedIn](https://linkedin.com/in/pranavr)")

# ── Apply filters ─────────────────────────────────────────────────────────────
df = df_full.copy()
if sel_year:
    df = df[df["year"].isin(sel_year)]
if sel_region != "All":
    df = df[df["region"] == sel_region]
if sel_category != "All":
    df = df[df["category"] == sel_category]
if sel_quarter != "All":
    df = df[df["quarter"] == sel_quarter]

if df.empty:
    st.warning("No data matches the selected filters. Please adjust the sidebar.")
    st.stop()

# ── KPIs ──────────────────────────────────────────────────────────────────────
kpis = compute_kpis(df)

st.title("📊 Real-Time Sales Analytics Dashboard")
st.caption(f"Showing {len(df):,} orders · Filters: Year={sel_year} | Region={sel_region} | Category={sel_category} | Quarter={sel_quarter}")
st.divider()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("💰 Total Revenue",    f"₹{kpis['total_revenue']:,.0f}")
k2.metric("📈 Total Profit",     f"₹{kpis['total_profit']:,.0f}")
k3.metric("🛒 Total Orders",     f"{kpis['total_orders']:,}")
k4.metric("🧾 Avg Order Value",  f"₹{kpis['avg_order_value']:,.0f}")
k5.metric("📉 Avg Profit Margin",f"{kpis['avg_profit_margin']:.1f}%")

st.divider()

# ── Row 1: Revenue trend + Region breakdown ───────────────────────────────────
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📅 Monthly Revenue & Profit Trend")
    monthly = aggregate_monthly(df)
    chart_data = monthly.set_index("month_name")[["revenue", "profit"]]
    # Reorder months correctly
    month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    chart_data = chart_data.reindex([m for m in month_order if m in chart_data.index])
    st.line_chart(chart_data, color=["#185FA5", "#2ECC71"])
    st.caption("Blue = Revenue · Green = Profit")

with col2:
    st.subheader("🗺️ Revenue by Region")
    region_df = aggregate_by_region(df).set_index("region")[["revenue"]]
    st.bar_chart(region_df)

st.divider()

# ── Row 2: Category breakdown + Top products ──────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.subheader("🏷️ Revenue by Category")
    cat_df = aggregate_by_category(df)
    cat_display = cat_df[["category","revenue","profit","orders","avg_margin"]].copy()
    cat_display.columns = ["Category","Revenue (₹)","Profit (₹)","Orders","Avg Margin %"]
    cat_display["Revenue (₹)"] = cat_display["Revenue (₹)"].map("₹{:,.0f}".format)
    cat_display["Profit (₹)"]  = cat_display["Profit (₹)"].map("₹{:,.0f}".format)
    cat_display["Avg Margin %"]= cat_display["Avg Margin %"].map("{:.1f}%".format)
    st.dataframe(cat_display, use_container_width=True, hide_index=True)

with col4:
    st.subheader("🏆 Top 10 Products by Revenue")
    prod_df = aggregate_by_product(df).head(10)
    prod_chart = prod_df.set_index("product")[["revenue"]]
    st.bar_chart(prod_chart)

st.divider()

# ── Row 3: Salesperson leaderboard + Profit margin ────────────────────────────
col5, col6 = st.columns(2)

with col5:
    st.subheader("👤 Salesperson Leaderboard")
    sales_df = aggregate_by_salesperson(df)
    for i, row in sales_df.iterrows():
        rank   = i + 1
        medal  = ["🥇","🥈","🥉"].pop(0) if rank <= 3 else f"#{rank}"
        pct    = row["revenue"] / sales_df["revenue"].sum() * 100
        st.markdown(f"**{medal} {row['salesperson']}** — ₹{row['revenue']:,.0f} &nbsp; `{pct:.1f}%`")
        st.progress(pct / 100)

with col6:
    st.subheader("📉 Profit Margin by Category")
    margin_df = aggregate_by_category(df).set_index("category")[["avg_margin"]]
    margin_df.columns = ["Avg Profit Margin %"]
    st.bar_chart(margin_df)

st.divider()

# ── Row 4: Revenue growth MoM ─────────────────────────────────────────────────
st.subheader("📈 Month-over-Month Revenue Growth %")
monthly_growth = aggregate_monthly(df).dropna(subset=["revenue_growth_pct"])
growth_chart = monthly_growth.set_index("month_name")[["revenue_growth_pct"]]
growth_chart = growth_chart.reindex([m for m in month_order if m in growth_chart.index])
st.bar_chart(growth_chart)
st.caption("Positive = revenue grew vs prior month · Negative = declined")

st.divider()

# ── Row 5: Discount analysis ──────────────────────────────────────────────────
st.subheader("🏷️ Discount Impact Analysis")
dc1, dc2, dc3 = st.columns(3)
dc1.metric("Avg Discount Given",    f"{df['discount_pct'].mean():.1f}%")
dc2.metric("Orders with Discount",  f"{(df['discount_pct'] > 0).sum():,}")
dc3.metric("Revenue Lost to Discounts",
           f"₹{(df['unit_price'] * df['quantity'] * df['discount_pct'] / 100).sum():,.0f}")

st.divider()

# ── Raw data explorer ─────────────────────────────────────────────────────────
with st.expander("🔎 Explore Raw Data"):
    search = st.text_input("Search by product or salesperson")
    display_df = df.copy()
    if search:
        mask = (
            display_df["product"].str.contains(search, case=False) |
            display_df["salesperson"].str.contains(search, case=False)
        )
        display_df = display_df[mask]
    st.dataframe(
        display_df[["order_id","date","region","category","product",
                    "salesperson","quantity","unit_price","discount_pct",
                    "revenue","profit","profit_margin"]].head(500),
        use_container_width=True,
        hide_index=True,
    )
    csv = display_df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download filtered data as CSV", csv, "filtered_sales.csv", "text/csv")

st.caption(
    "Built with Python · Pandas · Streamlit · ETL Pipeline | "
    "Pranav Rathore — github.com/pranavr"
)
