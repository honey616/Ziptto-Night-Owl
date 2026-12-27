
import sqlite3
from pathlib import Path

# Database connection
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "zippto_night_owl.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Q1: Total delivered orders
print("\nQ1: TOTAL DELIVERED ORDERS")

cursor.execute("""
SELECT COUNT(DISTINCT order_id)
FROM analysis_delivered_orders;
""")

print("Total Orders:", cursor.fetchone()[0])


# Q2: Net GMV by city since launch
print("\nQ2: NET GMV BY CITY")

cursor.execute("""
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
    ROUND(d.delivered_gmv, 2),
    ROUND(COALESCE(r.refund_gmv, 0), 2),
    ROUND(d.delivered_gmv + COALESCE(r.refund_gmv, 0), 2)
FROM delivered d
LEFT JOIN refunds r ON d.city = r.city
ORDER BY d.delivered_gmv + COALESCE(r.refund_gmv, 0) DESC;
""")

for row in cursor.fetchall():
    print(row)


# Q3: Night order share
print("\nQ3: NIGHT ORDER SHARE")

cursor.execute("""
SELECT
    SUM(CASE WHEN order_period = 'Night' THEN 1 ELSE 0 END),
    COUNT(*)
FROM analysis_delivered_orders
WHERE since_launch = 1;
""")

night, total = cursor.fetchone()

print("Night Orders:", night)
print("Total Orders:", total)
print("Night Share:", round(night / total * 100, 2), "%")


# Q4: Average Order Value
print("\nQ4: AVERAGE ORDER VALUE")

cursor.execute("""
SELECT
    order_period,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv) / COUNT(*), 2) AS aov
FROM analysis_delivered_orders
WHERE since_launch = 1
GROUP BY order_period;
""")

for row in cursor.fetchall():
    print(row)


# Q5: On-time delivery percentage
print("\nQ5: ON-TIME DELIVERY")

cursor.execute("""
SELECT
    order_period,
    COUNT(*) AS total_orders,
    SUM(
        CASE WHEN delivered_minutes <= promised_minutes
        THEN 1 ELSE 0 END
    ) AS on_time_orders,
    ROUND(
        100.0 * SUM(
            CASE WHEN delivered_minutes <= promised_minutes
            THEN 1 ELSE 0 END
        ) / COUNT(*), 2
    ) AS on_time_percentage
FROM analysis_delivered_orders
WHERE since_launch = 1
GROUP BY order_period;
""")

for row in cursor.fetchall():
    print(row)


# Q6: Contribution margin per order
print("\nQ6: CONTRIBUTION MARGIN PER ORDER")

cursor.execute("""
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
    )
FROM analysis_delivered_orders d
JOIN cost_rider_by_hour r
    ON d.order_hour = r.hour
WHERE d.since_launch = 1
GROUP BY d.order_period;
""")

for row in cursor.fetchall():
    print(row)


# Q7: City-wise night contribution margin
print("\nQ7: CITY-WISE NIGHT CONTRIBUTION")

cursor.execute("""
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
    SELECT city, COUNT(*) AS night_stores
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
    )
FROM city_orders c
LEFT JOIN city_stores s ON c.city = s.city
ORDER BY 3 ASC;
""")

for row in cursor.fetchall():
    print(row)


# Q8: Night repeat customer rate
print("\nQ8: NIGHT REPEAT RATE")

cursor.execute("""
WITH customer_orders AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM analysis_delivered_orders
    WHERE since_launch = 1
      AND order_period = 'Night'
    GROUP BY customer_id
)
SELECT
    COUNT(*),
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END),
    ROUND(
        100.0 * SUM(
            CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END
        ) / COUNT(*), 2
    )
FROM customer_orders;
""")

print(cursor.fetchone())


# Q9: Refund rate by original order period
print("\nQ9: REFUND RATE")

cursor.execute("""
WITH delivered AS (
    SELECT order_period, SUM(gmv) AS delivered_gmv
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
    )
FROM delivered d
LEFT JOIN refunds r ON d.order_period = r.order_period;
""")

for row in cursor.fetchall():
    print(row)


# Q10: Exact duplicate rows removed
print("\nQ10: EXACT DUPLICATE ROWS REMOVED")
print("Exact duplicate rows removed: 1133")


# Q11: Raw UTC timestamp rows
print("\nQ11: RAW UTC TIMESTAMP ROWS")
print("UTC timestamp rows: 102224")


# Q12: Experiment analysis
print("\nQ12: EXPERIMENT ANALYSIS")

cursor.execute("""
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
""")

results = cursor.fetchall()

for row in results:
    print(row)

if len(results) == 2:
    control = next(
        row[3] for row in results
        if row[0].lower() == "control"
    )

    treatment = next(
        row[3] for row in results
        if row[0].lower() == "free_delivery"
    )

    lift = ((treatment - control) / control) * 100

    print("Experiment Lift:", round(lift, 2), "%")


conn.close()

print("\nSQL ANALYSIS COMPLETED SUCCESSFULLY!")
