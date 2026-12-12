"""
Step 4: Run SQL queries + create charts (Matplotlib / Seaborn).
Charts are saved in outputs/charts and used in the README and report.
"""
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from config import DB_PATH, CHARTS, REPORTS

sns.set_theme(style="whitegrid", palette="deep")
conn = sqlite3.connect(DB_PATH)
q = lambda sql: pd.read_sql_query(sql, conn)

def save(name):
    plt.tight_layout()
    plt.savefig(CHARTS / f"{name}.png", dpi=150)
    plt.close()

# 1. Monthly revenue & profit trend
m = q("SELECT year_month, SUM(revenue) revenue, SUM(profit) profit FROM sales GROUP BY year_month ORDER BY 1")
plt.figure(figsize=(12, 5))
plt.plot(m["year_month"], m["revenue"], marker="o", label="Revenue")
plt.plot(m["year_month"], m["profit"], marker="o", label="Profit")
plt.xticks(rotation=60); plt.title("Monthly Revenue & Profit Trend"); plt.ylabel("Amount (INR)")
plt.legend(); save("01_monthly_trend")

# 2. Category revenue vs profit
c = q("""SELECT p.category, SUM(s.revenue) revenue, SUM(s.profit) profit
         FROM sales s JOIN products p USING(product_id) GROUP BY p.category""")
c.set_index("category").plot(kind="bar", figsize=(9, 5))
plt.title("Revenue vs Profit by Category"); plt.xticks(rotation=0); save("02_category_perf")

# 3. Store performance
s = q("""SELECT st.store_name, SUM(s.revenue) revenue FROM sales s
         JOIN stores st USING(store_id) GROUP BY st.store_name ORDER BY revenue DESC""")
plt.figure(figsize=(9, 5)); sns.barplot(data=s, x="revenue", y="store_name")
plt.title("Revenue by Store"); save("03_store_revenue")

# 4. Discount vs margin
d = q("""SELECT discount_pct, SUM(profit)*100.0/SUM(revenue) margin_pct FROM sales GROUP BY discount_pct""")
plt.figure(figsize=(8, 5)); sns.barplot(data=d, x="discount_pct", y="margin_pct")
plt.title("Profit Margin % by Discount Level"); plt.xlabel("Discount %"); save("04_discount_vs_margin")

# 5. Heatmap: month vs category profit
h = q("""SELECT s.month, p.category, SUM(s.profit) profit FROM sales s
         JOIN products p USING(product_id) GROUP BY s.month, p.category""")
pivot = h.pivot(index="category", columns="month", values="profit")
plt.figure(figsize=(12, 5)); sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlGnBu")
plt.title("Profit Heatmap: Category x Month"); save("05_heatmap_category_month")

# 6. Top / bottom products
tp = q("""SELECT p.product_name, SUM(s.profit) profit FROM sales s
          JOIN products p USING(product_id) GROUP BY p.product_id ORDER BY profit DESC""")
plt.figure(figsize=(9, 8))
sns.barplot(data=pd.concat([tp.head(8), tp.tail(5)]), x="profit", y="product_name")
plt.title("Top 8 and Bottom 5 Products by Profit"); save("06_top_bottom_products")

# 7. Weekday pattern
w = q("SELECT weekday, SUM(revenue) revenue FROM sales GROUP BY weekday")
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
plt.figure(figsize=(9, 5)); sns.barplot(data=w, x="weekday", y="revenue", order=order)
plt.title("Revenue by Weekday"); plt.xticks(rotation=30); save("07_weekday")

# Save key insights numbers to a text file (to write README insights)
kpi = q("SELECT SUM(revenue) rev, SUM(profit) prof, COUNT(DISTINCT order_id) orders FROM sales").iloc[0]
best_cat = c.sort_values("profit", ascending=False).iloc[0]
worst_prod = tp.iloc[-1]
best_store = s.iloc[0]
disc = d.set_index("discount_pct")["margin_pct"]
insights = f"""KEY NUMBERS
Total revenue : {kpi.rev:,.0f}
Total profit  : {kpi.prof:,.0f}  (margin {kpi.prof/kpi.rev*100:.1f}%)
Total orders  : {int(kpi.orders):,}
Best category : {best_cat.category} (profit {best_cat.profit:,.0f})
Lowest-profit product : {worst_prod.product_name} (profit {worst_prod.profit:,.0f})
Top store     : {best_store.store_name} (revenue {best_store.revenue:,.0f})
Margin at 0% discount : {disc.get(0, float('nan')):.1f}%   | at 25% discount : {disc.get(25, float('nan')):.1f}%
"""
(REPORTS / "key_insights.txt").write_text(insights)
print(insights)
conn.close()
