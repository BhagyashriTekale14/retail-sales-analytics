-- =====================================================================
-- Retail Sales Analytics: Business Questions solved with SQL (SQLite)
-- =====================================================================

-- Q1. Overall KPIs
SELECT COUNT(DISTINCT order_id)              AS total_orders,
       ROUND(SUM(revenue), 2)                AS total_revenue,
       ROUND(SUM(profit), 2)                 AS total_profit,
       ROUND(SUM(profit) * 100.0 / SUM(revenue), 2) AS profit_margin_pct
FROM sales;

-- Q2. Revenue and profit by year (YoY growth using a window function)
WITH yearly AS (
    SELECT year, SUM(revenue) AS revenue, SUM(profit) AS profit
    FROM sales GROUP BY year
)
SELECT year, ROUND(revenue, 2) AS revenue, ROUND(profit, 2) AS profit,
       ROUND((revenue - LAG(revenue) OVER (ORDER BY year)) * 100.0
             / LAG(revenue) OVER (ORDER BY year), 2) AS revenue_growth_pct
FROM yearly;

-- Q3. Monthly revenue trend with 3-month moving average
WITH monthly AS (
    SELECT year_month, SUM(revenue) AS revenue FROM sales GROUP BY year_month
)
SELECT year_month, ROUND(revenue, 2) AS revenue,
       ROUND(AVG(revenue) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS moving_avg_3m
FROM monthly;

-- Q4. Category performance (JOIN + GROUP BY)
SELECT p.category,
       ROUND(SUM(s.revenue), 2) AS revenue,
       ROUND(SUM(s.profit), 2)  AS profit,
       ROUND(SUM(s.profit) * 100.0 / SUM(s.revenue), 2) AS margin_pct
FROM sales s JOIN products p ON s.product_id = p.product_id
GROUP BY p.category
ORDER BY profit DESC;

-- Q5. Top 10 products by profit
SELECT p.product_name, p.category,
       SUM(s.quantity) AS units_sold,
       ROUND(SUM(s.profit), 2) AS profit
FROM sales s JOIN products p ON s.product_id = p.product_id
GROUP BY p.product_id
ORDER BY profit DESC
LIMIT 10;

-- Q6. Bottom 5 products (loss makers / lowest profit)
SELECT p.product_name, p.category,
       ROUND(SUM(s.profit), 2) AS profit,
       ROUND(AVG(s.discount_pct), 1) AS avg_discount_pct
FROM sales s JOIN products p ON s.product_id = p.product_id
GROUP BY p.product_id
ORDER BY profit ASC
LIMIT 5;

-- Q7. Store ranking by revenue (RANK window function)
SELECT st.store_name, st.city,
       ROUND(SUM(s.revenue), 2) AS revenue,
       ROUND(SUM(s.profit), 2)  AS profit,
       RANK() OVER (ORDER BY SUM(s.revenue) DESC) AS revenue_rank
FROM sales s JOIN stores st ON s.store_id = st.store_id
GROUP BY st.store_id;

-- Q8. Does a higher discount hurt profit?
SELECT discount_pct,
       COUNT(*) AS orders,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(SUM(profit) * 100.0 / SUM(revenue), 2) AS margin_pct,
       ROUND(100.0 * SUM(is_loss) / COUNT(*), 2) AS pct_loss_orders
FROM sales
GROUP BY discount_pct
ORDER BY discount_pct;

-- Q9. Customer segment value
SELECT c.segment,
       COUNT(DISTINCT c.customer_id) AS customers,
       ROUND(SUM(s.revenue), 2) AS revenue,
       ROUND(SUM(s.revenue) / COUNT(DISTINCT c.customer_id), 2) AS revenue_per_customer
FROM sales s JOIN customers c ON s.customer_id = c.customer_id
WHERE c.customer_id <> 0
GROUP BY c.segment
ORDER BY revenue_per_customer DESC;

-- Q10. Top 10 customers (CTE + RANK)
WITH cust AS (
    SELECT customer_id, SUM(revenue) AS revenue, COUNT(*) AS orders
    FROM sales WHERE customer_id <> 0 GROUP BY customer_id
)
SELECT customer_id, ROUND(revenue, 2) AS revenue, orders,
       RANK() OVER (ORDER BY revenue DESC) AS rnk
FROM cust ORDER BY rnk LIMIT 10;

-- Q11. Best category in each store (window + CTE)
WITH x AS (
    SELECT st.store_name, p.category, SUM(s.profit) AS profit,
           ROW_NUMBER() OVER (PARTITION BY st.store_name ORDER BY SUM(s.profit) DESC) AS rn
    FROM sales s
    JOIN stores st ON s.store_id = st.store_id
    JOIN products p ON s.product_id = p.product_id
    GROUP BY st.store_name, p.category
)
SELECT store_name, category, ROUND(profit, 2) AS profit FROM x WHERE rn = 1;

-- Q12. Weekday sales pattern
SELECT weekday, COUNT(*) AS orders, ROUND(SUM(revenue), 2) AS revenue
FROM sales GROUP BY weekday ORDER BY revenue DESC;
