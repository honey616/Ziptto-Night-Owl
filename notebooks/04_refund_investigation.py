
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/cleaned")

# Load data
orders = pd.read_csv(DATA_PATH / "cleaned_orders_all.csv")

delivered = pd.read_csv(DATA_PATH / "delivered_orders.csv")
refunds = pd.read_csv(DATA_PATH / "refunds.csv")

print("=" * 70)
print("REFUND LINKAGE INVESTIGATION")
print("=" * 70)

# 1. Check order ID data types
print("\n1. ORDER ID DATA TYPES")

print("All orders:", orders["order_id"].dtype)
print("Delivered:", delivered["order_id"].dtype)
print("Refunds:", refunds["order_id"].dtype)


# 2. Display sample order IDs
print("\n2. SAMPLE DELIVERED ORDER IDs")

print(delivered["order_id"].head(15).to_list())

print("\nSAMPLE REFUND ORDER IDs")

print(refunds["order_id"].head(15).to_list())


# 3. Check status-wise order ID patterns
print("\n3. STATUS-WISE ORDER ID ANALYSIS")

print(
    orders.groupby("status")["order_id"]
    .agg(["count", "nunique"])
)


# 4. Compare IDs after removing whitespace
print("\n4. NORMALIZED ORDER ID MATCHING")

delivered_ids = set(
    delivered["order_id"]
    .dropna()
    .astype(str)
    .str.strip()
)

refund_ids = (
    refunds["order_id"]
    .dropna()
    .astype(str)
    .str.strip()
)

matched_ids = refund_ids[refund_ids.isin(delivered_ids)]

print("Matched refund rows:", len(matched_ids))
print("Unmatched refund rows:", len(refund_ids) - len(matched_ids))


# 5. Check whether refund IDs occur in all orders
print("\n5. REFUND IDs MATCHING ALL ORDER ROWS")

all_ids = set(
    orders["order_id"]
    .dropna()
    .astype(str)
    .str.strip()
)

all_matched = refund_ids[refund_ids.isin(all_ids)]

print("Refund IDs found in all orders:", len(all_matched))
print("Refund IDs not found:", len(refund_ids) - len(all_matched))


# 6. Display sample unmatched refund records
print("\n6. SAMPLE REFUND RECORDS")

print(
    refunds[
        [
            "order_id",
            "customer_id",
            "store_id",
            "status",
            "gmv",
            "created_at",
            "city"
        ]
    ].head(20).to_string(index=False)
)


# 7. Check duplicate IDs across statuses
print("\n7. ORDER IDs APPEARING IN MULTIPLE STATUSES")

status_counts = (
    orders.groupby("order_id")["status"]
    .nunique()
)

multi_status_ids = status_counts[status_counts > 1]

print("IDs appearing in multiple statuses:", len(multi_status_ids))

if len(multi_status_ids) > 0:

    print(
        orders[
            orders["order_id"].isin(multi_status_ids.index)
        ][
            ["order_id", "status", "gmv", "customer_id"]
        ].head(30).to_string(index=False)
    )


# 8. Final
print("\n" + "=" * 70)
print("INVESTIGATION COMPLETED")
print("=" * 70)
