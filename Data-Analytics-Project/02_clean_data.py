"""
Step 2: Data cleaning with Pandas + NumPy.
Prints a cleaning log (before/after) which you can paste in your report.
"""
import numpy as np
import pandas as pd
from config import RAW, PROCESSED

sales = pd.read_csv(RAW / "sales_raw.csv")
products = pd.read_csv(RAW / "products.csv")
customers = pd.read_csv(RAW / "customers.csv")
stores = pd.read_csv(RAW / "stores.csv")

log = []
def note(msg):
    log.append(msg)
    print(msg)

note(f"Raw sales rows: {len(sales):,}")

# 1) Duplicates
dups = sales.duplicated().sum()
sales = sales.drop_duplicates()
note(f"Removed {dups:,} duplicate rows")

# 2) Dates: handle two formats
d1 = pd.to_datetime(sales["order_date"], format="%Y-%m-%d", errors="coerce")
d2 = pd.to_datetime(sales["order_date"], format="%d/%m/%Y", errors="coerce")
sales["order_date"] = d1.fillna(d2)
bad_dates = sales["order_date"].isna().sum()
sales = sales.dropna(subset=["order_date"])
note(f"Fixed mixed date formats; dropped {bad_dates} unparseable dates")

# 3) Quantity: missing, negative, outliers
miss_q = sales["quantity"].isna().sum()
invalid_q = ((sales["quantity"] <= 0) | (sales["quantity"] > 100)).sum()
sales.loc[(sales["quantity"] <= 0) | (sales["quantity"] > 100), "quantity"] = np.nan
median_q = sales["quantity"].median()
sales["quantity"] = sales["quantity"].fillna(median_q).astype(int)
note(f"Quantity: {miss_q} missing + {invalid_q} invalid values replaced with median ({median_q:.0f})")

# 4) Missing customers -> 0 = 'Unknown / Walk-in'
miss_c = sales["customer_id"].isna().sum()
sales["customer_id"] = sales["customer_id"].fillna(0).astype(int)
note(f"{miss_c} missing customer_id set to 0 (walk-in customer)")
customers = pd.concat([pd.DataFrame([{"customer_id": 0, "customer_name": "Walk-in",
                                      "segment": "Regular", "city": "Unknown"}]), customers])

# 5) Text standardisation
products["product_name"] = products["product_name"].str.strip().str.title()
products["category"] = products["category"].str.strip().str.title()
customers["city"] = customers["city"].str.strip().str.title()
note("Standardised text (strip + title case) in product, category and city columns")

# 6) Feature engineering
sales = sales.merge(products[["product_id", "cost_price", "unit_price"]], on="product_id", how="left")
sales["gross_sales"] = sales["unit_price"] * sales["quantity"]
sales["discount_amt"] = sales["gross_sales"] * sales["discount_pct"] / 100
sales["revenue"] = (sales["gross_sales"] - sales["discount_amt"]).round(2)
sales["total_cost"] = (sales["cost_price"] * sales["quantity"]).round(2)
sales["profit"] = (sales["revenue"] - sales["total_cost"]).round(2)
sales["year"] = sales["order_date"].dt.year
sales["month"] = sales["order_date"].dt.month
sales["month_name"] = sales["order_date"].dt.strftime("%b")
sales["year_month"] = sales["order_date"].dt.strftime("%Y-%m")
sales["quarter"] = "Q" + sales["order_date"].dt.quarter.astype(str)
sales["weekday"] = sales["order_date"].dt.day_name()
sales["is_loss"] = np.where(sales["profit"] < 0, 1, 0)

sales = sales.drop(columns=["cost_price", "unit_price"])
note(f"Clean sales rows: {len(sales):,}")
note("Added columns: revenue, total_cost, profit, year, month, quarter, weekday, is_loss")

sales.to_csv(PROCESSED / "sales_clean.csv", index=False)
products.to_csv(PROCESSED / "products_clean.csv", index=False)
customers.to_csv(PROCESSED / "customers_clean.csv", index=False)
stores.to_csv(PROCESSED / "stores_clean.csv", index=False)

(PROCESSED / "cleaning_log.txt").write_text("\n".join(log))
