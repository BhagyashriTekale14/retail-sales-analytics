"""
Step 6: Export one flat, analysis-ready CSV for Tableau (all tables joined).
"""
import sqlite3
import pandas as pd
from config import DB_PATH, ROOT

conn = sqlite3.connect(DB_PATH)
df = pd.read_sql_query("""
SELECT s.order_id, s.order_date, s.year, s.quarter, s.month, s.month_name, s.year_month, s.weekday,
       st.store_name, st.city AS store_city, st.region,
       p.product_name, p.category,
       c.customer_id, c.segment AS customer_segment,
       s.quantity, s.discount_pct, s.gross_sales, s.discount_amt, s.revenue, s.total_cost, s.profit, s.is_loss
FROM sales s
JOIN stores st   ON s.store_id = st.store_id
JOIN products p  ON s.product_id = p.product_id
JOIN customers c ON s.customer_id = c.customer_id
""", conn)
out = ROOT / "tableau" / "retail_sales_for_tableau.csv"
df.to_csv(out, index=False)
print(f"Tableau file ready: {out} ({len(df):,} rows)")
conn.close()
