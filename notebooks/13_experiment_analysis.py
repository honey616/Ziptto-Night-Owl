"""
Experiment analysis: Free Delivery vs Control
Run from project root:
    python notebooks/13_experiment_analysis.py

Uses assigned customers as the analysis unit (intention-to-treat).
Primary outcomes: night-order conversion and night orders per assigned user.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "cleaned"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

ASSIGNMENT_FILE = DATA_DIR / "experiment_assignment.csv"
ORDERS_FILE = DATA_DIR / "analysis_delivered_orders.csv"

assignment = pd.read_csv(ASSIGNMENT_FILE)
orders = pd.read_csv(ORDERS_FILE)

# Validate required columns before analysis.
required_assignment = {"customer_id", "experiment_group", "assigned_at"}
required_orders = {
    "order_id", "customer_id", "order_date", "order_period",
    "gmv", "discount", "delivery_fee", "order_hour", "since_launch"
}
missing_a = required_assignment - set(assignment.columns)
missing_o = required_orders - set(orders.columns)
if missing_a or missing_o:
    raise ValueError(
        f"Missing assignment columns: {sorted(missing_a)}; "
        f"missing order columns: {sorted(missing_o)}"
    )

assignment["assigned_at"] = pd.to_datetime(assignment["assigned_at"], errors="coerce")
orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")

# Keep one assignment per customer; stop if assignment data is inconsistent.
if assignment["customer_id"].duplicated().any():
    raise ValueError("Duplicate customer assignments found. Resolve before experiment analysis.")
if assignment["assigned_at"].isna().any():
    raise ValueError("Some assignment dates could not be parsed.")

groups = set(assignment["experiment_group"].dropna().str.lower())
if not {"control", "free_delivery"}.issubset(groups):
    raise ValueError(f"Expected control and free_delivery groups; found {groups}")

# Intention-to-treat: every assigned customer remains in their original group,
# including customers with zero night orders.
analysis = orders.merge(
    assignment[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

# Use orders placed on/after each customer's assignment date.
analysis = analysis[
    (analysis["order_date"] >= analysis["assigned_at"].dt.normalize())
    & (analysis["since_launch"] == 1)
    & (analysis["order_period"].astype(str).str.lower() == "night")
].copy()

# Aggregate to one row per randomized/assigned customer.
customer_outcomes = (
    assignment[["customer_id", "experiment_group"]]
    .merge(
        analysis.groupby("customer_id").agg(
            night_orders=("order_id", "nunique"),
            night_gmv=("gmv", "sum"),
            night_discount=("discount", "sum"),
            night_delivery_fee=("delivery_fee", "sum"),
            night_order_count=("order_id", "nunique")
        ).reset_index(),
        on="customer_id",
        how="left",
        validate="one_to_one"
    )
)
for col in ["night_orders", "night_gmv", "night_discount", "night_delivery_fee", "night_order_count"]:
    customer_outcomes[col] = customer_outcomes[col].fillna(0)

customer_outcomes["converted"] = (customer_outcomes["night_orders"] > 0).astype(int)

# Variable contribution per night order, using the challenge's cost assumptions.
costs = pd.read_csv(DATA_DIR / "cost_rider_by_hour.csv")
rider_cost_map = costs.set_index("hour")["rider_cost_per_order"].to_dict()
analysis["rider_cost"] = analysis["order_hour"].map(rider_cost_map)
if analysis["rider_cost"].isna().any():
    raise ValueError("Rider cost missing for one or more order hours.")

analysis["variable_contribution"] = (
    (analysis["gmv"] - analysis["discount"]) * 0.22
    + analysis["delivery_fee"]
    - 7.0
    - analysis["rider_cost"]
)

contribution_by_customer = (
    analysis.groupby("customer_id")["variable_contribution"]
    .sum()
    .rename("night_variable_contribution")
    .reset_index()
)
customer_outcomes = customer_outcomes.merge(
    contribution_by_customer, on="customer_id", how="left"
)
customer_outcomes["night_variable_contribution"] = (
    customer_outcomes["night_variable_contribution"].fillna(0)
)

# Summary by assigned group.
summary = customer_outcomes.groupby("experiment_group").agg(
    assigned_users=("customer_id", "nunique"),
    converted_users=("converted", "sum"),
    night_orders=("night_orders", "sum"),
    night_gmv=("night_gmv", "sum"),
    night_variable_contribution=("night_variable_contribution", "sum")
).reset_index()

summary["conversion_rate_pct"] = 100 * summary["converted_users"] / summary["assigned_users"]
summary["night_orders_per_assigned_user"] = summary["night_orders"] / summary["assigned_users"]
summary["aov"] = np.where(summary["night_orders"] > 0, summary["night_gmv"] / summary["night_orders"], 0)
summary["contribution_per_assigned_user"] = (
    summary["night_variable_contribution"] / summary["assigned_users"]
)
summary["contribution_per_night_order"] = np.where(
    summary["night_orders"] > 0,
    summary["night_variable_contribution"] / summary["night_orders"],
    0
)

# Two-proportion z-test for conversion, with a 95% CI for the absolute difference.
control = customer_outcomes[customer_outcomes["experiment_group"].str.lower() == "control"]
treatment = customer_outcomes[customer_outcomes["experiment_group"].str.lower() == "free_delivery"]

n_c, n_t = len(control), len(treatment)
x_c, x_t = int(control["converted"].sum()), int(treatment["converted"].sum())
p_c, p_t = x_c / n_c, x_t / n_t
diff = p_t - p_c
pooled = (x_c + x_t) / (n_c + n_t)
se_test = np.sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
z_stat = diff / se_test if se_test else 0
p_value_conversion = 2 * stats.norm.sf(abs(z_stat))
se_ci = np.sqrt(p_c * (1 - p_c) / n_c + p_t * (1 - p_t) / n_t)
ci_low = diff - 1.96 * se_ci
ci_high = diff + 1.96 * se_ci

# Welch t-test for per-assigned-customer order frequency.
freq_test = stats.ttest_ind(
    treatment["night_orders"], control["night_orders"], equal_var=False
)

# Bootstrap 95% CI for difference in mean night orders per assigned user.
rng = np.random.default_rng(20261227)
c_values = control["night_orders"].to_numpy()
t_values = treatment["night_orders"].to_numpy()
bootstrap_diffs = np.empty(5000)
for i in range(len(bootstrap_diffs)):
    c_sample = rng.choice(c_values, size=len(c_values), replace=True)
    t_sample = rng.choice(t_values, size=len(t_values), replace=True)
    bootstrap_diffs[i] = t_sample.mean() - c_sample.mean()
freq_ci_low, freq_ci_high = np.percentile(bootstrap_diffs, [2.5, 97.5])

control_freq = c_values.mean()
treatment_freq = t_values.mean()
lift_pct = ((treatment_freq / control_freq) - 1) * 100 if control_freq else np.nan

# AOV is an order-level descriptive metric, not the primary randomized outcome.
order_aov = analysis.groupby("experiment_group").agg(
    night_order_count=("order_id", "nunique"),
    night_gmv=("gmv", "sum")
)
order_aov["aov"] = order_aov["night_gmv"] / order_aov["night_order_count"]

print("\nFREE DELIVERY EXPERIMENT — INTENTION-TO-TREAT")
print("Analysis window: assigned date onward, since launch, Night orders only")
print("\nGROUP SUMMARY")
print(summary.round(4).to_string(index=False))

print("\nCONVERSION (AT LEAST ONE NIGHT ORDER)")
print(f"Control:      {p_c:.4%} ({x_c}/{n_c})")
print(f"Free delivery:{p_t:.4%} ({x_t}/{n_t})")
print(f"Absolute difference: {diff:.4%}")
print(f"95% CI for difference: [{ci_low:.4%}, {ci_high:.4%}]")
print(f"Two-sided two-proportion z-test p-value: {p_value_conversion:.6g}")

print("\nNIGHT ORDERS PER ASSIGNED USER")
print(f"Control: {control_freq:.4f}")
print(f"Free delivery: {treatment_freq:.4f}")
print(f"Relative lift: {lift_pct:.2f}%")
print(f"95% bootstrap CI for absolute difference: [{freq_ci_low:.4f}, {freq_ci_high:.4f}]")
print(f"Welch t-test p-value: {freq_test.pvalue:.6g}")

print("\nORDER-LEVEL AOV (DESCRIPTIVE)")
print(order_aov.round(2).to_string())

print("\nCONTRIBUTION MARGIN (VARIABLE ONLY; EXCLUDES SHARED FIXED NIGHT-STORE COST)")
print("This is a descriptive per-order/per-assigned-user comparison.")
print(summary[[
    "experiment_group", "contribution_per_night_order",
    "contribution_per_assigned_user"
]].round(2).to_string(index=False))

# Save reproducible outputs.
summary.to_csv(REPORT_DIR / "experiment_group_summary.csv", index=False)
customer_outcomes.to_csv(REPORT_DIR / "experiment_customer_level_outcomes.csv", index=False)
order_aov.to_csv(REPORT_DIR / "experiment_aov_summary.csv")

stats_report = pd.DataFrame([{
    "conversion_control": p_c,
    "conversion_free_delivery": p_t,
    "conversion_difference": diff,
    "conversion_ci_95_low": ci_low,
    "conversion_ci_95_high": ci_high,
    "conversion_p_value": p_value_conversion,
    "orders_per_user_control": control_freq,
    "orders_per_user_free_delivery": treatment_freq,
    "orders_per_user_lift_pct": lift_pct,
    "orders_per_user_difference_ci_95_low": freq_ci_low,
    "orders_per_user_difference_ci_95_high": freq_ci_high,
    "orders_per_user_welch_p_value": freq_test.pvalue
}])
stats_report.to_csv(REPORT_DIR / "experiment_statistical_tests.csv", index=False)

print("\nSaved:")
print("- reports/experiment_group_summary.csv")
print("- reports/experiment_customer_level_outcomes.csv")
print("- reports/experiment_aov_summary.csv")
print("- reports/experiment_statistical_tests.csv")
print("\nNote: Shared fixed night-store costs are excluded from treatment-vs-control contribution comparison.")
