
import pandas as pd
import json
from pathlib import Path

# =====================================================
# 1. PATHS AND LOAD DATA
# =====================================================

DATA_PATH = Path("data/cleaned")
OUTPUT_PATH = Path("reports")
OUTPUT_PATH.mkdir(exist_ok=True)

orders = pd.read_csv(DATA_PATH / "analysis_delivered_orders.csv")
refunds = pd.read_csv(DATA_PATH / "analysis_refunds.csv")
stores = pd.read_csv(DATA_PATH / "stores.csv")
assignments = pd.read_csv(DATA_PATH / "experiment_assignment.csv")
rider_cost = pd.read_csv(DATA_PATH / "cost_rider_by_hour.csv")

with open(DATA_PATH / "cost_sheet.json", "r", encoding="utf-8") as f:
    costs = json.load(f)

orders["since_launch"] = (
    orders["since_launch"].astype(str).str.lower() == "true"
)

refunds["original_since_launch"] = (
    refunds["original_since_launch"]
    .astype(str).str.lower() == "true"
)

# =====================================================
# 2. FILTER SINCE LAUNCH
# =====================================================

launch_orders = orders[
    orders["since_launch"]
].copy()

launch_refunds = refunds[
    refunds["original_since_launch"]
].copy()

night_orders = launch_orders[
    launch_orders["order_period"] == "Night"
].copy()

day_orders = launch_orders[
    launch_orders["order_period"] == "Day"
].copy()

print("=" * 75)
print("ZIPTTO NIGHT OWL - 12 BUSINESS QUESTIONS ANALYSIS")
print("=" * 75)

# =====================================================
# Q1. TOTAL DELIVERED ORDERS AFTER CLEANING
# =====================================================

q1 = len(orders)

print("\nQ1. TOTAL UNIQUE DELIVERED ORDERS")
print(q1)


# =====================================================
# Q2. NET GMV BY CITY SINCE LAUNCH
# =====================================================

city_gmv = (
    launch_orders.groupby("city")["gmv"].sum()
    .rename("delivered_gmv")
)

city_refunds = (
    launch_refunds.groupby("original_city")["gmv"].sum()
    .rename("refund_gmv")
)

q2 = pd.concat(
    [city_gmv, city_refunds],
    axis=1
).fillna(0)

q2["net_gmv"] = (
    q2["delivered_gmv"] + q2["refund_gmv"]
)

q2 = q2.sort_values("net_gmv", ascending=False)

print("\nQ2. NET GMV BY CITY SINCE LAUNCH")
print(q2.round(2).to_string())


# =====================================================
# Q3. NIGHT ORDER SHARE SINCE LAUNCH
# =====================================================

q3_night_count = len(night_orders)
q3_total_count = len(launch_orders)

q3 = (
    q3_night_count / q3_total_count * 100
    if q3_total_count else 0
)

print("\nQ3. NIGHT ORDER SHARE")
print("Night orders:", q3_night_count)
print("Total delivered orders:", q3_total_count)
print(f"Night order share: {q3:.2f}%")


# =====================================================
# Q4. AVERAGE ORDER VALUE NIGHT VS DAY
# =====================================================

q4 = pd.DataFrame({
    "period": ["Night", "Day"],
    "orders": [len(night_orders), len(day_orders)],
    "total_gmv": [
        night_orders["gmv"].sum(),
        day_orders["gmv"].sum()
    ]
})

q4["average_order_value"] = (
    q4["total_gmv"] / q4["orders"]
)

print("\nQ4. AVERAGE ORDER VALUE")
print(q4.round(2).to_string(index=False))


# =====================================================
# Q5. ON-TIME DELIVERY PERCENTAGE
# =====================================================

launch_orders["on_time"] = (
    launch_orders["delivered_minutes"]
    <= launch_orders["promised_minutes"]
)

q5 = (
    launch_orders.groupby("order_period")["on_time"]
    .agg(["sum", "count", "mean"])
)

q5["on_time_percentage"] = q5["mean"] * 100

print("\nQ5. ON-TIME DELIVERY PERCENTAGE")
print(q5.round(2).to_string())


# =====================================================
# Q6 AND Q7. CONTRIBUTION MARGIN
# =====================================================

gross_margin = float(costs["gross_margin_on_goods"])
packaging_cost = float(costs["packaging_cost_per_order"])
night_store_cost = float(
    costs["night_store_cost_per_store_per_night_inr"]
)

# Map rider cost by order hour
rider_cost_map = rider_cost.set_index(
    "hour"
)["rider_cost_per_order"]

launch_orders["rider_cost"] = (
    launch_orders["order_hour"].map(rider_cost_map)
)

if launch_orders["rider_cost"].isna().any():
    raise ValueError("Missing rider cost for one or more order hours.")

# Net revenue
launch_orders["net_revenue"] = (
    gross_margin *
    (launch_orders["gmv"] - launch_orders["discount"])
    + launch_orders["delivery_fee"]
)

# Contribution before night store fixed costs
launch_orders["contribution_before_store_cost"] = (
    launch_orders["net_revenue"]
    - launch_orders["rider_cost"]
    - packaging_cost
)

# Night store fixed cost applies only to night-enabled stores
stores["night_enabled"] = (
    stores["night_enabled"]
    .astype(str).str.strip().str.lower()
    .isin(["true", "1", "yes"])
)

night_enabled_stores = stores[
    stores["night_enabled"]
].copy()

# Determine complete dataset end date.
# Include every calendar night since launch, including zero-order nights.
all_orders = pd.read_csv(
    DATA_PATH / "cleaned_orders_all.csv"
)

all_orders["order_date"] = pd.to_datetime(
    all_orders["order_date"],
    errors="coerce"
)

end_date = all_orders["order_date"].max().normalize()
launch_date = pd.Timestamp("2026-09-28")

if pd.isna(end_date) or end_date < launch_date:
    raise ValueError("Invalid dataset end date for night store costs.")

night_count = len(
    pd.date_range(
        start=launch_date,
        end=end_date,
        freq="D"
    )
)

# Fixed store-night costs, including nights with zero orders
total_night_store_cost = (
    len(night_enabled_stores)
    * night_count
    * night_store_cost
)

# Day contribution margin per order
day_margin = launch_orders[
    launch_orders["order_period"] == "Day"
]["contribution_before_store_cost"].mean()

# Total night contribution includes all night store fixed costs
night_orders_for_margin = launch_orders[
    launch_orders["order_period"] == "Night"
]

night_total_contribution = (
    night_orders_for_margin[
        "contribution_before_store_cost"
    ].sum()
    - total_night_store_cost
)

night_margin = (
    night_total_contribution / len(night_orders_for_margin)
    if len(night_orders_for_margin) else 0
)

q6 = pd.DataFrame({
    "period": ["Night", "Day"],
    "orders": [
        len(night_orders_for_margin),
        len(day_orders)
    ],
    "contribution_margin_per_order": [
        night_margin,
        day_margin
    ]
})

print("\nQ6. CONTRIBUTION MARGIN PER ORDER")
print("Dataset end date:", end_date.date())
print("Night store count:", len(night_enabled_stores))
print("Number of nights since launch:", night_count)
print("Total night store fixed cost:", round(total_night_store_cost, 2))
print(q6.round(2).to_string(index=False))


# =====================================================
# Q7. CITY WITH MOST NEGATIVE NIGHT CONTRIBUTION
# =====================================================

night_city = (
    night_orders_for_margin.groupby("city")
    ["contribution_before_store_cost"].sum()
    .rename("contribution_before_store_cost")
)

night_city_orders = (
    night_orders_for_margin.groupby("city")
    .size()
    .rename("night_orders")
)

city_store_counts = (
    night_enabled_stores.groupby("city")
    .size()
    .rename("night_enabled_stores")
)

q7 = pd.concat(
    [night_city, night_city_orders, city_store_counts],
    axis=1
).fillna(0)

q7["night_store_fixed_cost"] = (
    q7["night_enabled_stores"]
    * night_count
    * night_store_cost
)

q7["total_night_contribution"] = (
    q7["contribution_before_store_cost"]
    - q7["night_store_fixed_cost"]
)

q7["contribution_margin_per_night_order"] = (
    q7["total_night_contribution"]
    / q7["night_orders"].replace(0, pd.NA)
)

q7 = q7.sort_values(
    "contribution_margin_per_night_order"
)

print("\nQ7. CITY WITH MOST NEGATIVE NIGHT CONTRIBUTION")
print(q7.round(2).to_string())

print(
    "\nMost negative city:",
    q7["contribution_margin_per_night_order"].idxmin()
)


# =====================================================
# Q8. NIGHT REPEAT RATE
# =====================================================

night_customer_counts = (
    night_orders_for_margin.groupby("customer_id")
    .size()
)

customers_with_night_orders = len(night_customer_counts)

repeat_customers = int(
    (night_customer_counts >= 2).sum()
)

q8 = (
    repeat_customers / customers_with_night_orders * 100
    if customers_with_night_orders else 0
)

print("\nQ8. NIGHT REPEAT RATE")
print("Customers with at least one night order:", customers_with_night_orders)
print("Customers with 2 or more night orders:", repeat_customers)
print(f"Night repeat rate: {q8:.2f}%")


# =====================================================
# Q9. REFUND RATE NIGHT VS DAY
# =====================================================

refund_gmv_by_period = (
    launch_refunds.groupby("original_order_period")["gmv"]
    .sum()
)

delivered_gmv_by_period = (
    launch_orders.groupby("order_period")["gmv"]
    .sum()
)

q9 = pd.DataFrame({
    "delivered_gmv": delivered_gmv_by_period,
    "refund_gmv": refund_gmv_by_period
}).fillna(0)

q9["refunded_gmv_absolute"] = q9["refund_gmv"].abs()

q9["refund_rate_percentage"] = (
    q9["refunded_gmv_absolute"]
    / q9["delivered_gmv"].replace(0, pd.NA)
    * 100
)

print("\nQ9. REFUND RATE NIGHT VS DAY")
print(q9.round(2).to_string())


# =====================================================
# Q10. DUPLICATE ROWS REMOVED
# =====================================================

raw_orders = pd.read_csv(
    Path("data/raw/1797833337810-zippto_night_owl_v1.1")
    / "orders.csv"
)

q10 = int(raw_orders.duplicated().sum())

print("\nQ10. EXACT DUPLICATE ROWS REMOVED")
print(q10)


# =====================================================
# Q11. RAW UTC TIMESTAMP ROWS
# =====================================================

q11 = int(
    raw_orders["created_at"]
    .astype(str)
    .str.strip()
    .str.endswith("Z")
    .sum()
)

print("\nQ11. RAW UTC TIMESTAMP ROWS")
print(q11)


# =====================================================
# Q12. EXPERIMENT ANALYSIS
# =====================================================

experiment_orders = launch_orders[
    ["order_id", "customer_id", "order_period"]
].merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

experiment_summary = (
    assignments.groupby("experiment_group")["customer_id"]
    .nunique()
    .rename("assigned_users")
    .to_frame()
)

night_experiment_orders = experiment_orders[
    experiment_orders["order_period"] == "Night"
]

night_counts = (
    night_experiment_orders.groupby("experiment_group")
    ["order_id"].nunique()
    .rename("night_orders")
)

experiment_summary = experiment_summary.join(
    night_counts
).fillna({"night_orders": 0})

experiment_summary["night_orders_per_assigned_user"] = (
    experiment_summary["night_orders"]
    / experiment_summary["assigned_users"]
)

print("\nQ12. EXPERIMENT ANALYSIS")
print(experiment_summary.round(4).to_string())

if (
    "free_delivery" in experiment_summary.index
    and "control" in experiment_summary.index
):
    free_rate = experiment_summary.loc[
        "free_delivery",
        "night_orders_per_assigned_user"
    ]

    control_rate = experiment_summary.loc[
        "control",
        "night_orders_per_assigned_user"
    ]

    lift = (
        (free_rate - control_rate) / control_rate * 100
        if control_rate else 0
    )

    print(f"\nFree delivery lift: {lift:.2f}%")
else:
    lift = None
    print("Experiment groups missing; lift not calculated.")


# =====================================================
# 13. SAVE RESULTS
# =====================================================

q2.to_csv(OUTPUT_PATH / "q2_net_gmv_by_city.csv")
q4.to_csv(OUTPUT_PATH / "q4_average_order_value.csv", index=False)
q5.to_csv(OUTPUT_PATH / "q5_on_time_delivery.csv")
q6.to_csv(OUTPUT_PATH / "q6_contribution_margin.csv", index=False)
q7.to_csv(OUTPUT_PATH / "q7_city_night_contribution.csv")
q9.to_csv(OUTPUT_PATH / "q9_refund_rate.csv")
experiment_summary.to_csv(
    OUTPUT_PATH / "q12_experiment_analysis.csv"
)

print("\n" + "=" * 75)
print("ALL 12 QUESTIONS ANALYSIS COMPLETED")
print("Reports saved in:", OUTPUT_PATH)
print("=" * 75)
