
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/cleaned")

print("=" * 70)
print("ZIPTTO NIGHT OWL - ANALYSIS DATA PREPARATION")
print("=" * 70)

# =====================================================
# 1. LOAD DATA
# =====================================================

delivered = pd.read_csv(
    DATA_PATH / "delivered_orders.csv"
)

refunds = pd.read_csv(
    DATA_PATH / "refunds.csv"
)

print("\n1. ORIGINAL DATA")
print("Delivered rows:", len(delivered))
print("Refund rows:", len(refunds))


# =====================================================
# 2. DEDUPLICATE DELIVERED ORDERS
# =====================================================

# Audit confirmed all repeated IDs have identical
# business values, so retain one record per order_id.

analysis_delivered = delivered.drop_duplicates(
    subset=["order_id"],
    keep="first"
).copy()

print("\n2. DELIVERED ORDER DEDUPLICATION")
print("Original delivered rows:", len(delivered))
print("Unique delivered orders:", len(analysis_delivered))
print(
    "Duplicate delivered rows removed:",
    len(delivered) - len(analysis_delivered)
)


# =====================================================
# 3. CREATE ORIGINAL REFUND ORDER ID
# =====================================================

refunds["original_order_id"] = (
    refunds["order_id"]
    .astype(str)
    .str.replace(r"-R$", "", regex=True)
)


# =====================================================
# 4. PREPARE DELIVERED ORDER LOOKUP
# =====================================================

lookup_columns = [
    "order_id",
    "customer_id",
    "store_id",
    "city",
    "created_at_ist",
    "order_date",
    "order_hour",
    "order_period",
    "since_launch",
    "gmv",
    "discount",
    "delivery_fee"
]

delivered_lookup = analysis_delivered[
    lookup_columns
].copy()

delivered_lookup = delivered_lookup.rename(
    columns={
        "order_id": "original_order_id",
        "customer_id": "original_customer_id",
        "store_id": "original_store_id",
        "city": "original_city",
        "created_at_ist": "original_created_at_ist",
        "order_date": "original_order_date",
        "order_hour": "original_order_hour",
        "order_period": "original_order_period",
        "since_launch": "original_since_launch",
        "gmv": "original_gmv",
        "discount": "original_discount",
        "delivery_fee": "original_delivery_fee"
    }
)


# =====================================================
# 5. LINK REFUNDS TO ORIGINAL ORDERS
# =====================================================

analysis_refunds = refunds.merge(
    delivered_lookup,
    on="original_order_id",
    how="left",
    validate="many_to_one",
    indicator=True
)

matched_count = int(
    (analysis_refunds["_merge"] == "both").sum()
)

unmatched_count = int(
    (analysis_refunds["_merge"] == "left_only").sum()
)

print("\n3. REFUND LINKAGE")
print("Total refund rows:", len(analysis_refunds))
print("Matched refund rows:", matched_count)
print("Unmatched refund rows:", unmatched_count)

# Keep the original refund row count unchanged
assert len(analysis_refunds) == len(refunds)


# =====================================================
# 6. CHECK CUSTOMER, STORE AND CITY MATCHING
# =====================================================

matched_refunds = analysis_refunds[
    analysis_refunds["_merge"] == "both"
]

customer_matches = (
    matched_refunds["customer_id"]
    == matched_refunds["original_customer_id"]
)

store_matches = (
    matched_refunds["store_id"]
    == matched_refunds["original_store_id"]
)

city_matches = (
    matched_refunds["city"]
    == matched_refunds["original_city"]
)

print("\n4. REFUND DIMENSION VALIDATION")
print("Customer matches:", int(customer_matches.sum()))
print("Store matches:", int(store_matches.sum()))
print("City matches:", int(city_matches.sum()))


# =====================================================
# 7. SAVE ANALYSIS-READY FILES
# =====================================================

analysis_delivered.to_csv(
    DATA_PATH / "analysis_delivered_orders.csv",
    index=False
)

analysis_refunds.to_csv(
    DATA_PATH / "analysis_refunds.csv",
    index=False
)


# =====================================================
# 8. FINAL SUMMARY
# =====================================================

print("\n5. FINAL ANALYSIS DATA")

print(
    "Unique delivered orders:",
    analysis_delivered["order_id"].nunique()
)

print(
    "Preserved refund rows:",
    len(analysis_refunds)
)

print(
    "Refund rows with original order period:",
    int(analysis_refunds["original_order_period"].notna().sum())
)

print(
    "Refund rows since launch:",
    int(analysis_refunds["original_since_launch"].fillna(False).sum())
)

print("\nGenerated files:")
print("- analysis_delivered_orders.csv")
print("- analysis_refunds.csv")

print("\n" + "=" * 70)
print("ANALYSIS DATA PREPARATION COMPLETED")
print("=" * 70)
