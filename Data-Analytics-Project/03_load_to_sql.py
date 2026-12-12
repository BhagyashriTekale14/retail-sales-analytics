"""
Step 3: Load clean data into a SQLite database (relational tables).
"""
import sqlite3
import pandas as pd
from config import PROCESSED, DB_PATH

if DB_PATH.exists():
    DB_PATH.unlink()

conn = sqlite3.connect(DB_PATH)
conn.executescript("""
CREATE TABLE stores    (store_id INTEGER PRIMARY KEY, store_name TEXT, city TEXT, region TEXT);
CREATE TABLE products  (product_id INTEGER PRIMARY KEY, product_name TEXT, category TEXT,
                        cost_price REAL, unit_price REAL);
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, customer_name TEXT, segment TEXT, city TEXT);
CREATE TABLE sales (
    order_id INTEGER, order_date TEXT, store_id INTEGER, customer_id INTEGER, product_id INTEGER,
    quantity INTEGER, discount_pct REAL, gross_sales REAL, discount_amt REAL, revenue REAL,
    total_cost REAL, profit REAL, year INTEGER, month INTEGER, month_name TEXT,
    year_month TEXT, quarter TEXT, weekday TEXT, is_loss INTEGER,
    FOREIGN KEY (store_id) REFERENCES stores(store_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
CREATE INDEX idx_sales_date ON sales(order_date);
CREATE INDEX idx_sales_product ON sales(product_id);
""")

for t in ["stores", "products", "customers", "sales"]:
    df = pd.read_csv(PROCESSED / f"{t}_clean.csv")
    df.to_sql(t, conn, if_exists="append", index=False)
    print(f"Loaded {len(df):,} rows into '{t}'")

conn.commit()
conn.close()
print(f"Database ready: {DB_PATH}")
