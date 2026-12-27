
import pandas as pd
import json
from pathlib import Path

# =====================================================
# 1. PROJECT PATHS
# =====================================================

DATA_PATH = Path("data/cleaned")

print("=" * 70)
print("ZIPTTO NIGHT OWL - DATA VALIDATION")
print("=" * 70)


# =====================================================
# 2. LOAD CLEANED DATA
# =====================================================

orders = pd.read_csv(DATA_PATH / "cleaned_orders_all.csv")
delivered = pd.read_csv(DATA_PATH / "delivered_orders.csv")
refunds = pd.read_csv(DATA_PATH / "refunds.csv")

customers = pd.read_csv(DATA_PATH / "customers.csv")
stores = pd.read_csv(DATA_PATH / "stores.csv")
riders = pd.read_csv(DATA_PATH / "riders.csv")

experiment = pd.read_csv(
    DATA_PATH / "experiment_assignment.csv"
)

rider_cost = pd.read_csv(
    DATA_PATH / "cost_rider_by_hour.csv"
)

with open(
    DATA_PATH / "cost_sheet.json",
    "r",
    encoding="utf-8"
) as file:
    cost_sheet = json.load(file)


# =====================================================
# 3. BASIC DATA SUMMARY
# =====================================================

print("\n1. BASIC DATA SUMMARY")

print("All cleaned rows:", len(orders))
print("Delivered rows:", len(delivered))
print("Refund rows:", len(refunds))
print("Customers:", len(customers))
print("Stores:", len(stores))
print("Riders:", len(riders))
print("Experiment assignments:", len(experiment))


# =====================================================
# 4. MISSING VALUES IN DELIVERED ORDERS
# =====================================================

print("\n2. MISSING VALUES IN DELIVERED ORDERS")

important_columns = [
    "order_id",
    "customer_id",
    "store_id",
    "city",
    "created_at_ist",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes"
]

for col in important_columns:

    if col in delivered.columns:

        print(
            f"{col}: {delivered[col].isna().sum()}"
        )


# =====================================================
# 5. DUPLICATE ORDER ID ANALYSIS
# =====================================================

print("\n3. DUPLICATE ORDER ID ANALYSIS")

duplicate_order_ids = (
    orders["order_id"].value_counts()
)

duplicate_order_ids = duplicate_order_ids[
    duplicate_order_ids > 1
]

print(
    "Order IDs appearing more than once:",
    len(duplicate_order_ids)
)

print(
    "Rows belonging to repeated order IDs:",
    int(
        orders["order_id"].isin(
            duplicate_order_ids.index
        ).sum()
    )
)

print("\nSample repeated order IDs:")

print(duplicate_order_ids.head(10))


# =====================================================
# 6. REFUND VALIDATION
# =====================================================

print("\n4. REFUND VALIDATION")

print("Total refund rows:", len(refunds))

print(
    "Negative GMV refund rows:",
    int((refunds["gmv"] < 0).sum())
)

print(
    "Total refund GMV:",
    refunds["gmv"].sum()
)

print(
    "Positive refund GMV rows:",
    int((refunds["gmv"] > 0).sum())
)

delivered_ids = set(
    delivered["order_id"].dropna()
)

refunds["has_delivered_order"] = (
    refunds["order_id"].isin(delivered_ids)
)

print(
    "Refund rows linked to delivered order IDs:",
    int(refunds["has_delivered_order"].sum())
)

print(
    "Refund rows without delivered order ID match:",
    int((~refunds["has_delivered_order"]).sum())
)


# =====================================================
# 7. DELIVERY TIME VALIDATION
# =====================================================

print("\n5. DELIVERY TIME VALIDATION")

print(
    "Missing delivered_minutes:",
    delivered["delivered_minutes"].isna().sum()
)

print(
    "Missing promised_minutes:",
    delivered["promised_minutes"].isna().sum()
)

valid_delivery_time = delivered.dropna(
    subset=["delivered_minutes", "promised_minutes"]
)

on_time_count = (
    valid_delivery_time["delivered_minutes"]
    <= valid_delivery_time["promised_minutes"]
).sum()

late_count = (
    valid_delivery_time["delivered_minutes"]
    > valid_delivery_time["promised_minutes"]
).sum()

print("Valid delivery time rows:", len(valid_delivery_time))
print("Delivered within promised time:", int(on_time_count))
print("Delivered after promised time:", int(late_count))


# =====================================================
# 8. NIGHT-ENABLED STORE VALIDATION
# =====================================================

print("\n6. NIGHT STORE VALIDATION")

night_enabled = (
    stores["night_enabled"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
)

print("Total stores:", len(stores))
print("Night-enabled stores:", int(night_enabled.sum()))
print("Non-night-enabled stores:", int((~night_enabled).sum()))

print("\nStore night_enabled values:")

print(stores["night_enabled"].value_counts(dropna=False))


# =====================================================
# 9. RIDER COST VALIDATION
# =====================================================

print("\n7. RIDER COST VALIDATION")

print(
    rider_cost.sort_values("hour").to_string(index=False)
)


# =====================================================
# 10. EXPERIMENT GROUP VALIDATION
# =====================================================

print("\n8. EXPERIMENT GROUP VALIDATION")

print("\nExperiment group counts:")

print(
    experiment["experiment_group"].value_counts(
        dropna=False
    )
)

print(
    "\nUnique assigned customers:",
    experiment["customer_id"].nunique()
)

print(
    "Duplicate customer assignments:",
    experiment["customer_id"].duplicated().sum()
)

print("\nUnique customers per experiment group:")

print(
    experiment.groupby("experiment_group")["customer_id"]
    .nunique()
)


# =====================================================
# 11. CUSTOMER MATCHING
# =====================================================

print("\n9. CUSTOMER MATCHING")

customer_ids = set(
    customers["customer_id"].dropna()
)

customer_match = orders["customer_id"].isin(
    customer_ids
)

print("Orders with matching customer:", int(customer_match.sum()))
print("Orders without matching customer:", int((~customer_match).sum()))


# =====================================================
# 12. STORE MATCHING
# =====================================================

print("\n10. STORE MATCHING")

store_ids = set(
    stores["store_id"].dropna()
)

store_match = orders["store_id"].isin(
    store_ids
)

print("Orders with matching store:", int(store_match.sum()))
print("Orders without matching store:", int((~store_match).sum()))


# =====================================================
# 13. RIDER MATCHING
# =====================================================

print("\n11. RIDER MATCHING")

rider_ids = set(
    riders["rider_id"].dropna()
)

rider_match = orders["rider_id"].isin(
    rider_ids
)

print("Orders with matching rider:", int(rider_match.sum()))
print("Orders without matching rider:", int((~rider_match).sum()))


# =====================================================
# 14. COST SHEET VALIDATION
# =====================================================

print("\n12. COST SHEET VALUES")

for key, value in cost_sheet.items():

    print(f"{key}: {value}")


# =====================================================
# 15. FINAL VALIDATION SUMMARY
# =====================================================

print("\n" + "=" * 70)
print("FINAL VALIDATION SUMMARY")
print("=" * 70)

print("Cleaned order rows:", len(orders))
print("Delivered orders:", len(delivered))
print("Refund rows:", len(refunds))
print("Repeated order IDs:", len(duplicate_order_ids))
print("Night-enabled stores:", int(night_enabled.sum()))
print("Valid delivery time rows:", len(valid_delivery_time))

print("\nDATA VALIDATION COMPLETED SUCCESSFULLY!")
print("=" * 70)
