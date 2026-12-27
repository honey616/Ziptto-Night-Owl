
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/cleaned")

delivered = pd.read_csv(DATA_PATH / "delivered_orders.csv")
refunds = pd.read_csv(DATA_PATH / "refunds.csv")

print("=" * 70)
print("DUPLICATE REFUND AND ORDER ANALYSIS")
print("=" * 70)

# 1. Normalize refund IDs
refunds["original_order_id"] = (
    refunds["order_id"]
    .astype(str)
    .str.replace(r"-R$", "", regex=True)
)

# 2. Count delivered rows per original order ID
delivered_counts = (
    delivered.groupby("order_id")
    .size()
    .reset_index(name="delivered_row_count")
)

duplicate_delivered = delivered_counts[
    delivered_counts["delivered_row_count"] > 1
]

print("\n1. DELIVERED ORDER ID DUPLICATES")

print("Delivered rows:", len(delivered))
print("Unique delivered order IDs:", delivered["order_id"].nunique())
print("Repeated delivered order IDs:", len(duplicate_delivered))

print(
    "Extra delivered rows from repeated IDs:",
    len(delivered) - delivered["order_id"].nunique()
)

print("\nSample repeated delivered IDs:")

print(duplicate_delivered.head(20).to_string(index=False))


# 3. Count refund rows per original order ID
refund_counts = (
    refunds.groupby("original_order_id")
    .size()
    .reset_index(name="refund_row_count")
)

duplicate_refunds = refund_counts[
    refund_counts["refund_row_count"] > 1
]

print("\n2. REFUND ID DUPLICATES")

print("Refund rows:", len(refunds))
print("Unique original refund IDs:", refunds["original_order_id"].nunique())
print("Repeated original refund IDs:", len(duplicate_refunds))

print("\nSample repeated refund IDs:")

print(duplicate_refunds.head(20).to_string(index=False))


# 4. Identify refund IDs that match multiple delivered rows
check = refund_counts.merge(
    delivered_counts,
    left_on="original_order_id",
    right_on="order_id",
    how="left"
)

check["delivered_row_count"] = (
    check["delivered_row_count"].fillna(0).astype(int)
)

check["extra_join_rows"] = (
    check["refund_row_count"]
    * (check["delivered_row_count"] - 1).clip(lower=0)
)

print("\n3. JOIN MULTIPLICATION ANALYSIS")

print(
    "Refund IDs matching multiple delivered rows:",
    int((check["delivered_row_count"] > 1).sum())
)

print(
    "Expected extra rows from duplicate delivered IDs:",
    int(check["extra_join_rows"].sum())
)

print("\nSample affected refund IDs:")

print(
    check[check["delivered_row_count"] > 1]
    .head(20)
    .to_string(index=False)
)


# 5. Inspect one affected original order in detail
affected = check[
    check["delivered_row_count"] > 1
]

if not affected.empty:

    sample_id = affected.iloc[0]["original_order_id"]

    print("\n4. DETAILED SAMPLE:", sample_id)

    print("\nDelivered records:")

    print(
        delivered[
            delivered["order_id"] == sample_id
        ].to_string(index=False)
    )

    print("\nRefund records:")

    print(
        refunds[
            refunds["original_order_id"] == sample_id
        ].to_string(index=False)
    )


# 6. Final reconciliation
print("\n5. RECONCILIATION")

print("Raw refund rows:", len(refunds))

print(
    "Unique refund original IDs:",
    refunds["original_order_id"].nunique()
)

print(
    "Unique delivered IDs:",
    delivered["order_id"].nunique()
)

print("\n" + "=" * 70)
print("ANALYSIS COMPLETED")
print("=" * 70)
