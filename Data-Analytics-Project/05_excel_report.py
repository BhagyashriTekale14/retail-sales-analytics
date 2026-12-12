"""
Step 5: Automated Excel report (xlsxwriter): KPI sheet + pivot-style tables + native Excel charts.
Run this script every month -> a fresh management report in one click.
"""
import sqlite3
import pandas as pd
from config import DB_PATH, REPORTS

conn = sqlite3.connect(DB_PATH)
q = lambda sql: pd.read_sql_query(sql, conn)

kpi = q("SELECT COUNT(DISTINCT order_id) orders, SUM(revenue) revenue, SUM(profit) profit FROM sales").iloc[0]
monthly = q("SELECT year_month Month, ROUND(SUM(revenue),2) Revenue, ROUND(SUM(profit),2) Profit FROM sales GROUP BY year_month ORDER BY 1")
category = q("""SELECT p.category Category, ROUND(SUM(s.revenue),2) Revenue, ROUND(SUM(s.profit),2) Profit,
                ROUND(SUM(s.profit)*100.0/SUM(s.revenue),2) "Margin %"
                FROM sales s JOIN products p USING(product_id) GROUP BY p.category ORDER BY Profit DESC""")
stores = q("""SELECT st.store_name Store, ROUND(SUM(s.revenue),2) Revenue, ROUND(SUM(s.profit),2) Profit
              FROM sales s JOIN stores st USING(store_id) GROUP BY st.store_name ORDER BY Revenue DESC""")
products = q("""SELECT p.product_name Product, p.category Category, SUM(s.quantity) Units,
                ROUND(SUM(s.profit),2) Profit FROM sales s JOIN products p USING(product_id)
                GROUP BY p.product_id ORDER BY Profit DESC""")

out = REPORTS / "Retail_Sales_Report.xlsx"
with pd.ExcelWriter(out, engine="xlsxwriter") as xw:
    wb = xw.book
    hdr = wb.add_format({"bold": True, "bg_color": "#1F4E79", "font_color": "white", "border": 1})
    money = wb.add_format({"num_format": "#,##0"})
    big = wb.add_format({"bold": True, "font_size": 18, "num_format": "#,##0"})
    lab = wb.add_format({"bold": True, "font_color": "#555555"})
    title = wb.add_format({"bold": True, "font_size": 20, "font_color": "#1F4E79"})

    # --- Summary sheet
    ws = wb.add_worksheet("Summary")
    xw.sheets["Summary"] = ws
    ws.write("A1", "Retail Sales Report (Jan 2023 - Dec 2024)", title)
    for i, (label, val) in enumerate([("Total Orders", kpi.orders), ("Total Revenue", kpi.revenue),
                                      ("Total Profit", kpi.profit)]):
        ws.write(2, i * 3, label, lab)
        ws.write(3, i * 3, val, big)
    ws.write(4, 0, "Profit Margin %", lab)
    ws.write_formula(5, 0, "=ROUND(F4/D4*100,2)", big, kpi.profit / kpi.revenue * 100)
    ws.set_column("A:I", 18)

    for name, df in [("Monthly", monthly), ("Category", category), ("Stores", stores), ("Products", products)]:
        df.to_excel(xw, sheet_name=name, index=False)
        s = xw.sheets[name]
        for c, col in enumerate(df.columns):
            s.write(0, c, col, hdr)
        s.set_column(0, len(df.columns) - 1, 18, money)
        s.freeze_panes(1, 0)
        s.autofilter(0, 0, len(df), len(df.columns) - 1)

    # conditional formatting: red = loss / low profit
    xw.sheets["Products"].conditional_format(1, 3, len(products), 3,
        {"type": "3_color_scale", "min_color": "#F8696B", "mid_color": "#FFEB84", "max_color": "#63BE7B"})

    # native Excel charts
    ch = wb.add_chart({"type": "line"})
    n = len(monthly)
    ch.add_series({"name": "Revenue", "categories": ["Monthly", 1, 0, n, 0], "values": ["Monthly", 1, 1, n, 1]})
    ch.add_series({"name": "Profit", "categories": ["Monthly", 1, 0, n, 0], "values": ["Monthly", 1, 2, n, 2]})
    ch.set_title({"name": "Monthly Revenue & Profit"}); ch.set_size({"width": 800, "height": 350})
    ws.insert_chart("A9", ch)

    ch2 = wb.add_chart({"type": "column"})
    k = len(category)
    ch2.add_series({"name": "Profit", "categories": ["Category", 1, 0, k, 0], "values": ["Category", 1, 2, k, 2]})
    ch2.set_title({"name": "Profit by Category"}); ch2.set_size({"width": 500, "height": 300})
    ws.insert_chart("A27", ch2)

print(f"Excel report created: {out}")
conn.close()
