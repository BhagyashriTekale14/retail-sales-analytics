"""
Step 1: Generate a realistic SYNTHETIC retail dataset (NumPy + Pandas).
Deliberately injects dirty data (duplicates, blanks, wrong formats, typos)
so that the cleaning step (Step 2) has real work to do.
"""
import numpy as np
import pandas as pd
from config import RAW, SEED

rng = np.random.default_rng(SEED)

# ---------- Stores ----------
stores = pd.DataFrame({
    "store_id": [1, 2, 3, 4, 5],
    "store_name": ["Pune Camp", "Pune Kothrud", "Mumbai Andheri", "Nashik Road", "Nagpur Sadar"],
    "city": ["Pune", "Pune", "Mumbai", "Nashik", "Nagpur"],
    "region": ["West", "West", "West", "West", "Central"],
})

# ---------- Products ----------
categories = {
    "Grocery":     ["Rice 5kg", "Wheat Flour 5kg", "Cooking Oil 1L", "Sugar 1kg", "Tea 500g", "Pulses 1kg"],
    "Personal Care": ["Shampoo", "Soap Pack", "Toothpaste", "Face Wash", "Hair Oil"],
    "Stationery":  ["Notebook", "Pen Pack", "Marker Set", "Calculator", "File Folder"],
    "Electronics": ["USB Cable", "Earphones", "Power Bank", "Bulb LED", "Extension Board"],
    "Household":   ["Detergent 1kg", "Dish Wash", "Floor Cleaner", "Broom", "Storage Box"],
}
rows, pid = [], 1
for cat, items in categories.items():
    for item in items:
        cost = float(rng.integers(20, 900))
        margin = rng.uniform(0.05, 0.35)           # some products have very low margin
        rows.append([pid, item, cat, round(cost, 2), round(cost * (1 + margin), 2)])
        pid += 1
products = pd.DataFrame(rows, columns=["product_id", "product_name", "category", "cost_price", "unit_price"])

# ---------- Customers ----------
n_cust = 1500
customers = pd.DataFrame({
    "customer_id": np.arange(1, n_cust + 1),
    "customer_name": [f"Customer_{i}" for i in range(1, n_cust + 1)],
    "segment": rng.choice(["Regular", "Premium", "Wholesale"], n_cust, p=[0.7, 0.2, 0.1]),
    "city": rng.choice(["Pune", "Mumbai", "Nashik", "Nagpur"], n_cust, p=[0.45, 0.3, 0.15, 0.1]),
})

# ---------- Sales transactions (2 years) ----------
n = 50000
dates = pd.to_datetime("2023-01-01") + pd.to_timedelta(rng.integers(0, 730, n), unit="D")
# seasonality: more sales in Oct-Nov (festival season) and March
month_weight = dates.month.map({10: 1.6, 11: 1.8, 3: 1.3, 12: 1.2}).fillna(1.0).to_numpy()
keep = rng.random(n) < (month_weight / month_weight.max())
dates = dates[keep]
n = len(dates)

sales = pd.DataFrame({
    "order_id": np.arange(100000, 100000 + n),
    "order_date": dates,
    "store_id": rng.choice(stores["store_id"], n, p=[0.28, 0.24, 0.22, 0.14, 0.12]),
    "customer_id": rng.integers(1, n_cust + 1, n),
    "product_id": rng.choice(products["product_id"], n),
    "quantity": rng.integers(1, 8, n),
    "discount_pct": rng.choice([0, 0, 0, 5, 10, 15, 25], n),
})
sales = sales.sort_values("order_date").reset_index(drop=True)

# ---------- Inject dirty data ----------
sales["order_date"] = sales["order_date"].dt.strftime("%Y-%m-%d")

# 1) mixed date formats
idx = rng.choice(n, int(n * 0.03), replace=False)
sales.loc[idx, "order_date"] = pd.to_datetime(sales.loc[idx, "order_date"]).dt.strftime("%d/%m/%Y")
# 2) missing quantities and customers
sales.loc[rng.choice(n, int(n * 0.02), replace=False), "quantity"] = np.nan
sales.loc[rng.choice(n, int(n * 0.015), replace=False), "customer_id"] = np.nan
# 3) negative / absurd quantities (data entry errors)
sales.loc[rng.choice(n, 40, replace=False), "quantity"] = -1
sales.loc[rng.choice(n, 15, replace=False), "quantity"] = 999
# 4) exact duplicate rows
sales = pd.concat([sales, sales.sample(int(n * 0.02), random_state=SEED)], ignore_index=True)

# messy text in products / customers
products.loc[2, "product_name"] = "  cooking oil 1L "
products.loc[5, "category"] = "grocery"
customers.loc[rng.choice(n_cust, 60, replace=False), "city"] = "pune "

# ---------- Save ----------
stores.to_csv(RAW / "stores.csv", index=False)
products.to_csv(RAW / "products.csv", index=False)
customers.to_csv(RAW / "customers.csv", index=False)
sales.to_csv(RAW / "sales_raw.csv", index=False)

print(f"Generated: {len(sales):,} sales rows | {len(products)} products | {len(customers):,} customers | {len(stores)} stores")
