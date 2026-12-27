from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "cleaned"
REPORTS = ROOT / "reports"
REPORTS.mkdir(exist_ok=True)

assignment = pd.read_csv(DATA / "experiment_assignment.csv")
orders = pd.read_csv(DATA / "analysis_delivered_orders.csv")
costs = pd.read_csv(DATA / "cost_rider_by_hour.csv")
cost_sheet = json.loads((DATA / "cost_sheet.json").read_text(encoding="utf-8"))

assignment["assigned_at"] = pd.to_datetime(assignment["assigned_at"], errors="coerce")
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"], errors="coerce")
orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
orders["order_hour"] = pd.to_numeric(orders["order_hour"], errors="coerce")
for col in ["gmv", "discount", "delivery_fee"]:
    orders[col] = pd.to_numeric(orders[col], errors="coerce").fillna(0)

# Map rider cost by hour using the supplied hourly cost sheet.
costs["hour"] = pd.to_numeric(costs["hour"], errors="coerce")
costs["rider_cost_per_order"] = pd.to_numeric(costs["rider_cost_per_order"], errors="coerce")
if "rider_cost_per_order" not in costs.columns:
    raise ValueError("cost_rider_by_hour.csv must contain rider_cost_per_order.")
hour_cost = costs.set_index("hour")["rider_cost_per_order"].to_dict()
orders["rider_cost"] = orders["order_hour"].map(hour_cost)
if orders["rider_cost"].isna().any():
    missing = sorted(orders.loc[orders["rider_cost"].isna(), "order_hour"].dropna().unique().tolist())
    raise ValueError(f"Missing rider-cost mapping for order hours: {missing}")

# Keep all randomized users in the denominator, including users with zero orders.
base = assignment[["customer_id", "experiment_group", "assigned_at"]].copy()
base["assigned_date"] = base["assigned_at"].dt.normalize()

eligible = orders.merge(
    base[["customer_id", "experiment_group", "assigned_date"]],
    on="customer_id",
    how="inner",
)
eligible = eligible[
    (eligible["order_date"] >= eligible["assigned_date"])
    & (eligible["since_launch"].astype(int) == 1)
    & (eligible["order_period"].astype(str).str.lower() == "night")
].copy()

eligible["week_start"] = (
    eligible["created_at_ist"].dt.normalize()
    - pd.to_timedelta(eligible["created_at_ist"].dt.weekday, unit="D")
)
eligible["variable_contribution"] = (
    (eligible["gmv"] - eligible["discount"]) * float(cost_sheet["gross_margin_on_goods"])
    + eligible["delivery_fee"]
    - float(cost_sheet["packaging_cost_per_order"])
    - eligible["rider_cost"]
)

# Fixed assigned-user denominators for each experiment group.
denominators = base.groupby("experiment_group")["customer_id"].nunique().to_dict()
rows = []
for (week, group), frame in eligible.groupby(["week_start", "experiment_group"]):
    assigned_users = denominators[group]
    orders_n = len(frame)
    converted_users = frame["customer_id"].nunique()
    gmv = frame["gmv"].sum()
    contribution = frame["variable_contribution"].sum()
    rows.append({
        "week_start": week,
        "experiment_group": group,
        "assigned_users": assigned_users,
        "night_orders": orders_n,
        "converted_users": converted_users,
        "weekly_conversion_rate_pct": converted_users / assigned_users * 100,
        "night_orders_per_assigned_user": orders_n / assigned_users,
        "night_gmv": gmv,
        "aov": gmv / orders_n if orders_n else np.nan,
        "variable_contribution": contribution,
        "contribution_per_assigned_user": contribution / assigned_users,
        "contribution_per_night_order": contribution / orders_n if orders_n else np.nan,
    })

weekly = pd.DataFrame(rows)
if weekly.empty:
    raise ValueError("No eligible night experiment orders found. Check date and filter columns.")

weekly = weekly.sort_values(["week_start", "experiment_group"])
weekly["week_start"] = weekly["week_start"].dt.strftime("%Y-%m-%d")
weekly.to_csv(REPORTS / "experiment_weekly_trend.csv", index=False)

pivot = weekly.pivot(index="week_start", columns="experiment_group", values="night_orders_per_assigned_user")
if {"control", "free_delivery"}.issubset(pivot.columns):
    pivot["free_delivery_lift_pct_vs_control"] = (
        (pivot["free_delivery"] / pivot["control"]) - 1
    ) * 100
    pivot = pivot.reset_index()
    pivot.to_csv(REPORTS / "experiment_weekly_lift.csv", index=False)

print("\nWEEKLY EXPERIMENT TREND — NIGHT ORDERS")
print(weekly.to_string(index=False))
print("\nSaved:")
print("- reports/experiment_weekly_trend.csv")
if {"control", "free_delivery"}.issubset(weekly["experiment_group"].unique()):
    print("- reports/experiment_weekly_lift.csv")
print("\nNote: Weekly conversion is weekly active buyers divided by the full assigned-user group size.")
print("The denominator is not weekly active users; this keeps the intention-to-treat population fixed.")
print("Shared fixed night-store costs are excluded from this treatment-vs-control weekly comparison.")
