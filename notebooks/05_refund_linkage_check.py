
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/cleaned")

# Load files
delivered = pd.read_csv(DATA_PATH / "delivered_orders.csv")
refunds = pd.read_csv(DATA_PATH / "refunds.csv")

print("=" * 65)
print("REFUND ORIGINAL ORDER LINKAGE CHECK")
print("=" * 65)

# Remove -R suffix from refund order IDs
refunds["original_order_id"] = (
    refunds["order_id"]
    .astype(str)
    .str.replace(r"-R$", "", regex=True)
)

# Match refund IDs with delivered order IDs
delivered_lookup = delivered[
    [
        "order_id",
        "customer_id",
        "store_id",
        "city",
        "created_at_ist",
        "order_period",
        "since_launch"
    ]
].copy()

delivered_lookup = delivered_lookup.rename(
    columns={
        "order_id": "original_order_id",
        "customer_id": "delivered_customer_id",
        "store_id": "delivered_store_id",
        "city": "delivered_city",
        "created_at_ist": "delivered_created_at_ist",
        "order_period": "delivered_order_period",
        "since_launch": "delivered_since_launch"
    }
)

# Merge refunds with original delivered orders
matched = refunds.merge(
    delivered_lookup,
    on="original_order_id",
    how="left",
    indicator=True
)

# Match summary
print("\n1. REFUND LINKAGE SUMMARY")

print("Total refund rows:", len(refunds))

print(
    "Matched refund rows:",
    int((matched["_merge"] == "both").sum())
)

print(
    "Unmatched refund rows:",
    int((matched["_merge"] == "left_only").sum())
)

# Customer matching
customer_match = (
    matched["customer_id"]
    == matched["delivered_customer_id"]
)

print("\n2. CUSTOMER ID VALIDATION")

print(
    "Customer IDs matching:",
    int(customer_match.sum())
)

# Store matching
store_match = (
    matched["store_id"]
    == matched["delivered_store_id"]
)

print("\n3. STORE ID VALIDATION")

print(
    "Store IDs matching:",
    int(store_match.sum())
)

# City matching
city_match = (
    matched["city"]
    == matched["delivered_city"]
)

print("\n4. CITY VALIDATION")

print(
    "City matching:",
    int(city_match.sum())
)

# Refunds without original delivered order
unmatched = matched[
    matched["_merge"] == "left_only"
]

print("\n5. SAMPLE UNMATCHED REFUNDS")

print(
    unmatched[
        ["order_id", "original_order_id", "customer_id", "gmv"]
    ].head(10).to_string(index=False)
)

# Show sample matched records
print("\n6. SAMPLE MATCHED REFUNDS")

print(
    matched[
        matched["_merge"] == "both"
    ][
        [
            "order_id",
            "original_order_id",
            "gmv",
            "delivered_order_period",
            "delivered_since_launch"
        ]
    ].head(10).to_string(index=False)
)

# Save investigation result
matched.to_csv(
    DATA_PATH / "refund_linkage_check.csv",
    index=False
)

print("\nSaved: data/cleaned/refund_linkage_check.csv")

print("\n" + "=" * 65)
print("REFUND LINKAGE CHECK COMPLETED")
print("=" * 65)
