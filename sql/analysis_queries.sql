
-- =====================================================
-- ZIPTTO NIGHT OWL
-- SQL BUSINESS ANALYSIS
-- =====================================================

-- Q1. Total unique delivered orders
SELECT
    COUNT(DISTINCT order_id) AS total_delivered_orders
FROM analysis_delivered_orders;


-- Q2. Net GMV by city since launch
WITH delivered AS (
    SELECT city, SUM(gmv) AS delivered_gmv
    FROM analysis_delivered_orders
    WHERE since_launch = 1
    GROUP BY city
),
refunds AS (
    SELECT original_city AS city, SUM(gmv) AS refund_gmv
    FROM analysis_refunds
    WHERE original_since_launch = 1
    GROUP BY original_city
)
SELECT
    d.city,
    ROUND(d.delivered_gmv, 2) AS delivered_gmv,
    ROUND(COALESCE(r.refund_gmv, 0), 2) AS refund_gmv,
    ROUND(d.delivered_gmv + COALESCE(r.refund_gmv, 0), 2)
        AS net_gmv
FROM delivered d
LEFT JOIN refunds r ON d.city = r.city
ORDER BY net_gmv DESC;


-- Q3. Night order share since launch
SELECT
    SUM(CASE WHEN order_period = 'Night' THEN 1 ELSE 0 END)
        AS night_orders,
    COUNT(*) AS total_orders,
    ROUND(
        100.0 * SUM(
            CASE WHEN order_period = 'Night' THEN 1 ELSE 0 END
        ) / COUNT(*), 2
    ) AS night_share_percentage
FROM analysis_delivered_orders
WHERE since_launch = 1;


-- Q4. Average order value: Night vs Day
SELECT
    order_period,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv) / COUNT(*), 2) AS average_order_value
FROM analysis_delivered_orders
WHERE since_launch = 1
GROUP BY order_period;


-- Q5. On-time delivery percentage
SELECT
    order_period,
    COUNT(*) AS total_orders,
    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes
            THEN 1 ELSE 0
        END
    ) AS on_time_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1 ELSE 0
            END
        ) / COUNT(*), 2
    ) AS on_time_percentage
FROM analysis_delivered_orders
WHERE since_launch = 1
GROUP BY order_period;


-- Q6. Contribution margin per order
SELECT
    d.order_period,
    COUNT(*) AS total_orders,
    ROUND(
        (
            SUM(
                (d.gmv - d.discount) * 0.22
                + d.delivery_fee
                - 7.0
                - r.rider_cost_per_order
            )
            - CASE
                WHEN d.order_period = 'Night'
                THEN 16 * 57 * 2300
                ELSE 0
              END
        ) / COUNT(*), 2
    ) AS contribution_margin_per_order
FROM analysis_delivered_orders d
JOIN cost_rider_by_hour r
    ON d.order_hour = r.hour
WHERE d.since_launch = 1
GROUP BY d.order_period;


-- Q7. City-wise night contribution margin
WITH city_orders AS (
    SELECT
        d.city,
        COUNT(*) AS total_orders,
        SUM(
            (d.gmv - d.discount) * 0.22
            + d.delivery_fee
            - 7.0
            - r.rider_cost_per_order
        ) AS variable_contribution
    FROM analysis_delivered_orders d
    JOIN cost_rider_by_hour r
        ON d.order_hour = r.hour
    WHERE d.since_launch = 1
      AND d.order_period = 'Night'
    GROUP BY d.city
),
city_stores AS (
    SELECT
        city,
        COUNT(*) AS night_stores
    FROM stores
    WHERE night_enabled = 1
    GROUP BY city
)
SELECT
    c.city,
    c.total_orders,
    ROUND(
        (
            c.variable_contribution
            - COALESCE(s.night_stores, 0) * 57 * 2300
        ) / c.total_orders, 2
    ) AS contribution_per_order
FROM city_orders c
LEFT JOIN city_stores s ON c.city = s.city
ORDER BY contribution_per_order ASC;


-- Q8. Night repeat customer rate
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM analysis_delivered_orders
    WHERE since_launch = 1
      AND order_period = 'Night'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_night_customers,
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        AS repeat_customers,
    ROUND(
        100.0 * SUM(
            CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END
        ) / COUNT(*), 2
    ) AS repeat_rate_percentage
FROM customer_orders;


-- Q9. Refund rate by original order period
WITH delivered AS (
    SELECT
        order_period,
        SUM(gmv) AS delivered_gmv
    FROM analysis_delivered_orders
    WHERE since_launch = 1
    GROUP BY order_period
),
refunds AS (
    SELECT
        original_order_period AS order_period,
        SUM(ABS(gmv)) AS refund_gmv
    FROM analysis_refunds
    WHERE original_since_launch = 1
    GROUP BY original_order_period
)
SELECT
    d.order_period,
    ROUND(
        100.0 * COALESCE(r.refund_gmv, 0)
        / d.delivered_gmv, 2
    ) AS refund_rate_percentage
FROM delivered d
LEFT JOIN refunds r
    ON d.order_period = r.order_period;


-- Q10. Exact duplicate rows removed
-- Result from Python cleaning: 1,133


-- Q11. Raw UTC timestamp rows
-- Result from Python cleaning: 102,224


-- Q12. Experiment analysis
SELECT
    e.experiment_group,
    COUNT(DISTINCT e.customer_id) AS assigned_users,
    COUNT(d.order_id) AS night_orders,
    ROUND(
        1.0 * COUNT(d.order_id)
        / COUNT(DISTINCT e.customer_id), 4
    ) AS night_orders_per_user
FROM experiment_assignment e
LEFT JOIN analysis_delivered_orders d
    ON e.customer_id = d.customer_id
    AND d.since_launch = 1
    AND d.order_period = 'Night'
GROUP BY e.experiment_group;


-- END OF SQL ANALYSIS
