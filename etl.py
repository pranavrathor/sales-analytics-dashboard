"""
ETL Pipeline — cleans raw sales CSV and computes KPI aggregations.
Outputs processed CSVs to data/processed/
"""
import pandas as pd
import numpy as np
import os


def load_and_clean(path="data/raw/sales_data.csv"):
    """
    Loads raw sales data, enforces types, handles missing values,
    removes duplicates, and flags outliers.
    """
    print("Loading raw data...")
    df = pd.read_csv(path, parse_dates=["date"])

    # Drop duplicates
    before = len(df)
    df.drop_duplicates(subset=["order_id"], inplace=True)
    print(f"Removed {before - len(df)} duplicate rows")

    # Handle missing values
    df["discount_pct"].fillna(0, inplace=True)
    df.dropna(subset=["revenue", "product", "region"], inplace=True)

    # Type enforcement
    df["quantity"]    = df["quantity"].astype(int)
    df["revenue"]     = df["revenue"].astype(float)
    df["profit"]      = df["profit"].astype(float)
    df["unit_price"]  = df["unit_price"].astype(float)

    # Derived columns
    df["year"]        = df["date"].dt.year
    df["month"]       = df["date"].dt.month
    df["month_name"]  = df["date"].dt.strftime("%b")
    df["quarter"]     = df["date"].dt.quarter.map({1:"Q1",2:"Q2",3:"Q3",4:"Q4"})
    df["week"]        = df["date"].dt.isocalendar().week.astype(int)
    df["profit_margin"] = (df["profit"] / df["revenue"] * 100).round(2)

    # Outlier flag (revenue > 3 std devs)
    mean_rev = df["revenue"].mean()
    std_rev  = df["revenue"].std()
    df["is_outlier"] = (df["revenue"] > mean_rev + 3 * std_rev)

    print(f"Clean dataset: {len(df):,} rows, {df['is_outlier'].sum()} outliers flagged")
    return df


def compute_kpis(df):
    """Returns a dict of top-level business KPIs."""
    return {
        "total_revenue":   round(df["revenue"].sum(), 2),
        "total_profit":    round(df["profit"].sum(), 2),
        "total_orders":    len(df),
        "avg_order_value": round(df["revenue"].mean(), 2),
        "avg_profit_margin": round(df["profit_margin"].mean(), 2),
        "top_region":      df.groupby("region")["revenue"].sum().idxmax(),
        "top_category":    df.groupby("category")["revenue"].sum().idxmax(),
        "top_product":     df.groupby("product")["revenue"].sum().idxmax(),
        "top_salesperson": df.groupby("salesperson")["revenue"].sum().idxmax(),
    }


def aggregate_monthly(df):
    monthly = (
        df.groupby(["year", "month", "month_name"])
        .agg(revenue=("revenue","sum"), profit=("profit","sum"), orders=("order_id","count"))
        .reset_index()
        .sort_values(["year","month"])
    )
    monthly["revenue_growth_pct"] = monthly["revenue"].pct_change().mul(100).round(2)
    return monthly


def aggregate_by_region(df):
    return (
        df.groupby("region")
        .agg(revenue=("revenue","sum"), profit=("profit","sum"),
             orders=("order_id","count"), avg_margin=("profit_margin","mean"))
        .reset_index()
        .sort_values("revenue", ascending=False)
    )


def aggregate_by_category(df):
    return (
        df.groupby("category")
        .agg(revenue=("revenue","sum"), profit=("profit","sum"),
             orders=("order_id","count"), avg_margin=("profit_margin","mean"))
        .reset_index()
        .sort_values("revenue", ascending=False)
    )


def aggregate_by_product(df):
    return (
        df.groupby(["category","product"])
        .agg(revenue=("revenue","sum"), profit=("profit","sum"),
             units_sold=("quantity","sum"), orders=("order_id","count"))
        .reset_index()
        .sort_values("revenue", ascending=False)
    )


def aggregate_by_salesperson(df):
    return (
        df.groupby("salesperson")
        .agg(revenue=("revenue","sum"), profit=("profit","sum"),
             orders=("order_id","count"), avg_discount=("discount_pct","mean"))
        .reset_index()
        .sort_values("revenue", ascending=False)
    )


def run_etl():
    df = load_and_clean()
    os.makedirs("data/processed", exist_ok=True)

    df.to_csv("data/processed/clean_sales.csv", index=False)
    aggregate_monthly(df).to_csv("data/processed/monthly.csv", index=False)
    aggregate_by_region(df).to_csv("data/processed/by_region.csv", index=False)
    aggregate_by_category(df).to_csv("data/processed/by_category.csv", index=False)
    aggregate_by_product(df).to_csv("data/processed/by_product.csv", index=False)
    aggregate_by_salesperson(df).to_csv("data/processed/by_salesperson.csv", index=False)

    kpis = compute_kpis(df)
    print("\n── KPIs ──")
    for k, v in kpis.items():
        print(f"  {k}: {v}")

    print("\nETL complete. Processed files saved to data/processed/")
    return df, kpis


if __name__ == "__main__":
    run_etl()
