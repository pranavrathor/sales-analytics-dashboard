"""
Generates a realistic synthetic sales dataset for the dashboard.
Run this once to create data/raw/sales_data.csv
"""
import pandas as pd
import numpy as np
import os
import random

random.seed(42)
np.random.seed(42)

REGIONS     = ["North", "South", "East", "West"]
CATEGORIES  = ["Electronics", "Clothing", "Home & Kitchen", "Sports", "Books"]
PRODUCTS = {
    "Electronics":    ["Laptop", "Smartphone", "Headphones", "Tablet", "Smartwatch"],
    "Clothing":       ["T-Shirt", "Jeans", "Jacket", "Sneakers", "Dress"],
    "Home & Kitchen": ["Blender", "Coffee Maker", "Air Fryer", "Vacuum", "Toaster"],
    "Sports":         ["Yoga Mat", "Dumbbells", "Running Shoes", "Cycling Helmet", "Gym Bag"],
    "Books":          ["Fiction Novel", "Self Help", "Science", "Cookbook", "Biography"],
}
SALESPEOPLE = [
    "Aarav Shah", "Priya Menon", "Rohan Verma", "Sneha Iyer",
    "Karan Mehta", "Divya Nair", "Arjun Rao", "Meera Pillai",
]
BASE_PRICES = {
    "Laptop": 65000, "Smartphone": 35000, "Headphones": 4500, "Tablet": 28000, "Smartwatch": 12000,
    "T-Shirt": 799, "Jeans": 1899, "Jacket": 3499, "Sneakers": 2999, "Dress": 1599,
    "Blender": 2500, "Coffee Maker": 3200, "Air Fryer": 4800, "Vacuum": 6500, "Toaster": 1800,
    "Yoga Mat": 999, "Dumbbells": 1500, "Running Shoes": 3200, "Cycling Helmet": 1800, "Gym Bag": 1200,
    "Fiction Novel": 299, "Self Help": 349, "Science": 399, "Cookbook": 449, "Biography": 329,
}

rows = []
dates = pd.date_range("2023-01-01", "2024-12-31", freq="D")

for date in dates:
    # More orders on weekends and year-end
    n_orders = np.random.poisson(12)
    if date.weekday() >= 5:
        n_orders = int(n_orders * 1.3)
    if date.month in [11, 12]:
        n_orders = int(n_orders * 1.5)

    for _ in range(n_orders):
        category = random.choice(CATEGORIES)
        product  = random.choice(PRODUCTS[category])
        region   = random.choice(REGIONS)
        salesperson = random.choice(SALESPEOPLE)
        base_price  = BASE_PRICES[product]
        # Add ±20% price variation
        unit_price  = round(base_price * np.random.uniform(0.8, 1.2), 2)
        quantity    = int(np.random.choice([1, 1, 1, 2, 2, 3, 4], p=[0.4, 0.2, 0.15, 0.1, 0.07, 0.05, 0.03]))
        discount    = round(np.random.choice([0, 0, 0, 5, 10, 15, 20], p=[0.5, 0.15, 0.1, 0.1, 0.07, 0.05, 0.03]), 2)
        revenue     = round(unit_price * quantity * (1 - discount / 100), 2)
        cost        = round(revenue * np.random.uniform(0.45, 0.65), 2)
        profit      = round(revenue - cost, 2)

        rows.append({
            "order_id":    f"ORD-{len(rows)+1:06d}",
            "date":        date.strftime("%Y-%m-%d"),
            "region":      region,
            "category":    category,
            "product":     product,
            "salesperson": salesperson,
            "quantity":    quantity,
            "unit_price":  unit_price,
            "discount_pct":discount,
            "revenue":     revenue,
            "cost":        cost,
            "profit":      profit,
        })

df = pd.DataFrame(rows)
os.makedirs("data/raw", exist_ok=True)
df.to_csv("data/raw/sales_data.csv", index=False)
print(f"Generated {len(df):,} sales records → data/raw/sales_data.csv")
print(df.head())
