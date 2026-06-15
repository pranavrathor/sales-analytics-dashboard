# 📊 Real-Time Sales Analytics Dashboard

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Pandas](https://img.shields.io/badge/Pandas-2.2-darkblue?logo=pandas)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35-red?logo=streamlit)
![ETL](https://img.shields.io/badge/Pipeline-ETL-orange)
![License](https://img.shields.io/badge/License-MIT-green)

> A production-style sales analytics dashboard built with Python, Pandas, and Streamlit. Features a full ETL pipeline, KPI computation, interactive filters, and drill-down charts across region, category, product, and salesperson dimensions.

---

## 🖥️ Live Demo

> Run locally with `streamlit run app.py` (see setup below)

---

## 📌 Project Overview

This project simulates the kind of internal BI dashboard used by sales and operations teams. It ingests raw transactional sales data, runs a full **ETL pipeline** (clean → transform → aggregate), computes business KPIs, and presents them in an interactive Streamlit dashboard with sidebar filters for year, region, category, and quarter.

---

## ✨ Features

- 🔄 **ETL pipeline** — cleans raw CSV, handles missing values, detects outliers, engineers date features
- 📐 **KPI computation** — total revenue, profit, orders, avg order value, profit margin
- 📅 **Monthly trend charts** — revenue & profit over time with MoM growth %
- 🗺️ **Regional breakdown** — revenue and margin by North/South/East/West
- 🏷️ **Category & product drill-down** — ranked tables and bar charts
- 👤 **Salesperson leaderboard** — ranked by revenue with visual progress bars
- 🏷️ **Discount impact analysis** — avg discount, orders discounted, revenue lost
- 🔎 **Raw data explorer** — searchable table with CSV export button
- 🎛️ **Interactive sidebar filters** — filter by year, region, category, quarter — all charts update instantly

---

## 🏗️ Architecture

```
data/raw/sales_data.csv
        │
        ▼
src/generate_data.py   ← synthetic data generator (8,700+ records)
        │
        ▼
src/etl.py             ← clean · transform · aggregate · compute KPIs
        │
        ├── data/processed/monthly.csv
        ├── data/processed/by_region.csv
        ├── data/processed/by_category.csv
        ├── data/processed/by_product.csv
        └── data/processed/by_salesperson.csv
        │
        ▼
app.py                 ← Streamlit dashboard (filters → charts → tables)
```

---

## 🛠️ Tech Stack

| Layer | Tools |
|---|---|
| Data generation | Python, NumPy, random |
| ETL pipeline | Pandas (cleaning, transforms, aggregations) |
| KPI computation | Pandas groupby, agg, pct_change |
| Dashboard | Streamlit (line charts, bar charts, metrics, tables) |

---

## 📁 Project Structure

```
sales-analytics-dashboard/
│
├── src/
│   ├── generate_data.py   ← generates realistic synthetic sales CSV
│   └── etl.py             ← full ETL pipeline + KPI functions
│
├── data/
│   ├── raw/               ← sales_data.csv (auto-generated)
│   └── processed/         ← aggregated CSVs after ETL
│
├── app.py                 ← Streamlit dashboard
├── requirements.txt
└── README.md
```

---

## 🚀 Setup & Run

### 1. Clone the repository
```bash
git clone https://github.com/pranavr/sales-analytics-dashboard.git
cd sales-analytics-dashboard
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Generate sample data
```bash
python src/generate_data.py
```

### 4. Launch the dashboard
```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## 📊 Dataset

Synthetic dataset of **8,700+ sales transactions** across:
- **4 regions** — North, South, East, West
- **5 categories** — Electronics, Clothing, Home & Kitchen, Sports, Books
- **25 products** with realistic price ranges
- **8 salespeople**
- **2 years** of daily data (2023–2024) with seasonal patterns

---

## 🔍 Key Learnings

- ETL pipelines should separate concerns: ingestion → cleaning → transformation → aggregation
- Outlier detection using z-score (3 std deviations) before computing KPIs prevents skewed metrics
- Streamlit's `@st.cache_data` is essential for dashboard performance with large datasets
- Month-over-month growth requires careful handling of chronological ordering before `pct_change()`
- Sidebar filters applied before aggregation (not after) gives correct drill-down behaviour

---

## 📄 License

MIT License — free to use and modify.

---

## 👤 Author

**Pranav Rathore**
B.E. Computer Science & Engineering, AMC Engineering College, Bangalore (2026)
📧 pranavrathore1301@gmail.com
🔗 [LinkedIn](https://linkedin.com/in/pranavr) · [GitHub](https://github.com/pranavr)
