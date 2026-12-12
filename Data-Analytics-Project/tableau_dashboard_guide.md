# Tableau Dashboard Guide (Tableau Public - free)

Data file: `tableau/retail_sales_for_tableau.csv` (already joined: sales + store + product + customer)

## 1. Connect
Tableau Public -> Connect -> Text file -> select the CSV. Check that `order_date` is a Date type.

## 2. Create these sheets
| Sheet | Columns | Rows | Mark |
|---|---|---|---|
| KPI - Revenue | SUM(revenue) | - | Text |
| KPI - Profit | SUM(profit) | - | Text |
| KPI - Margin % | Calculated field: `SUM([profit]) / SUM([revenue])` | - | Text (format as %) |
| KPI - Orders | COUNTD(order_id) | - | Text |
| Monthly Trend | MONTH(order_date) (continuous) | SUM(revenue), SUM(profit) | Line, dual axis |
| Category Profit | category | SUM(profit) | Bar, colour by profit (red-green) |
| Store Revenue | store_name | SUM(revenue) | Bar, sorted descending |
| Discount vs Margin | discount_pct | Margin % | Bar (this is your key insight chart) |
| Top/Bottom Products | product_name | SUM(profit) | Bar, filter Top 8 + Bottom 5 |
| Heatmap | month_name x category | SUM(profit) | Highlight table |

## 3. Build the dashboard
- Size: Automatic (or 1200 x 800)
- Top row: 4 KPI tiles
- Middle: Monthly Trend (wide) + Category Profit
- Bottom: Store Revenue + Discount vs Margin + Heatmap
- Add filters: **Year, Region, Category, Customer Segment** (set "Apply to all worksheets")
- Add a Dashboard Action: click on a store -> filters all other charts
- Add a title: "Retail Sales & Profit Dashboard"

## 4. Publish
File -> Save to Tableau Public -> copy the link -> paste it in README.md (Live Dashboard section) and on your resume.
Take a screenshot and save it as `tableau/dashboard.png`.
