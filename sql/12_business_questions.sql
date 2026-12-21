-- ZIPPTO NIGHT OWL
-- M3: 12 Business Questions and SQL Queries
-- Database: SQLite


-- Q1. Which cities generate the highest GMV and revenue?
SELECT
    city,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(SUM(discount), 2) AS total_discount,
    ROUND(SUM(gmv - discount + delivery_fee), 2) AS customer_billing
FROM orders
WHERE status = 'DELIVERED'
  AND is_test = 0
GROUP BY city
ORDER BY total_gmv DESC;


-- Q2. Which hour bands generate the highest contribution margin?
SELECT
    hour_band,
    COUNT(*) AS total_orders,
    ROUND(SUM(net_revenue), 2) AS net_revenue,
    ROUND(SUM(contribution_margin), 2) AS total_contribution_margin,
    ROUND(AVG(contribution_margin), 2) AS margin_per_order
FROM orders_with_margin
GROUP BY hour_band
ORDER BY total_contribution_margin DESC;


-- Q3. What is the daily order and GMV trend?
SELECT
    SUBSTR(created_at_ist, 1, 10) AS order_date,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv), 2) AS daily_gmv,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM orders
WHERE status = 'DELIVERED'
  AND is_test = 0
GROUP BY SUBSTR(created_at_ist, 1, 10)
ORDER BY order_date;


-- Q4. What percentage of customers are repeat customers?
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS order_count
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_test = 0
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_customers,
    SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END)
        AS repeat_customers,
    ROUND(
        100.0 * SUM(
            CASE WHEN order_count > 1 THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS repeat_customer_percentage
FROM customer_orders;


-- Q5. Which stores have the highest delivered order volume?
SELECT
    o.store_id,
    s.city,
    s.night_enabled,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(o.gmv), 2) AS total_gmv,
    ROUND(AVG(o.gmv), 2) AS average_order_value
FROM orders o
LEFT JOIN stores s
    ON o.store_id = s.store_id
WHERE o.status = 'DELIVERED'
  AND o.is_test = 0
GROUP BY o.store_id, s.city, s.night_enabled
ORDER BY delivered_orders DESC
LIMIT 10;


-- Q6. Which cities have the highest late-delivery percentage?
SELECT
    city,
    COUNT(*) AS delivered_orders,
    SUM(
        CASE
            WHEN delivered_minutes > promised_minutes THEN 1
            ELSE 0
        END
    ) AS late_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes > promised_minutes THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS late_delivery_percentage
FROM orders
WHERE status = 'DELIVERED'
  AND is_test = 0
GROUP BY city
ORDER BY late_delivery_percentage DESC;


-- Q7. Which riders handle the most orders and what is their average delivery time?
SELECT
    rider_id,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(delivered_minutes), 2) AS average_delivery_minutes,
    SUM(
        CASE
            WHEN delivered_minutes > promised_minutes THEN 1
            ELSE 0
        END
    ) AS late_orders
FROM orders
WHERE status = 'DELIVERED'
  AND is_test = 0
GROUP BY rider_id
ORDER BY delivered_orders DESC
LIMIT 10;


-- Q8. Which promo codes generate the most orders and GMV?
SELECT
    COALESCE(promo_code, 'NO_PROMO') AS promo_code,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(SUM(discount), 2) AS total_discount,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM orders
WHERE status = 'DELIVERED'
  AND is_test = 0
GROUP BY COALESCE(promo_code, 'NO_PROMO')
ORDER BY delivered_orders DESC
LIMIT 15;


-- Q9. What is the order-status distribution by city?
SELECT
    city,
    status,
    COUNT(*) AS order_records,
    ROUND(SUM(gmv), 2) AS recorded_gmv
FROM orders
WHERE is_test = 0
GROUP BY city, status
ORDER BY city, order_records DESC;


-- Q10. How frequently do customers order?
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS total_orders
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_test = 0
    GROUP BY customer_id
)
SELECT
    CASE
        WHEN total_orders = 1 THEN '1 order'
        WHEN total_orders BETWEEN 2 AND 5 THEN '2-5 orders'
        WHEN total_orders BETWEEN 6 AND 10 THEN '6-10 orders'
        ELSE 'More than 10 orders'
    END AS customer_segment,
    COUNT(*) AS customers
FROM customer_orders
GROUP BY customer_segment
ORDER BY customers DESC;


-- Q11. Do night-enabled stores generate better contribution margin?
SELECT
    CASE
        WHEN night_enabled = 1 THEN 'Night-enabled'
        ELSE 'Not night-enabled'
    END AS store_category,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(SUM(contribution_margin), 2) AS total_contribution_margin,
    ROUND(AVG(contribution_margin), 2) AS margin_per_order
FROM orders_with_margin
GROUP BY night_enabled
ORDER BY margin_per_order DESC;


-- Q12. What is the refund-record rate compared with delivered orders by city?
WITH city_status AS (
    SELECT
        city,
        SUM(CASE WHEN status = 'DELIVERED' THEN 1 ELSE 0 END)
            AS delivered_orders,
        SUM(CASE WHEN status = 'REFUNDED' THEN 1 ELSE 0 END)
            AS refund_records
    FROM orders
    WHERE is_test = 0
    GROUP BY city
)
SELECT
    city,
    delivered_orders,
    refund_records,
    ROUND(
        100.0 * refund_records / NULLIF(delivered_orders, 0),
        2
    ) AS refund_record_rate_percentage
FROM city_status
ORDER BY refund_record_rate_percentage DESC;
