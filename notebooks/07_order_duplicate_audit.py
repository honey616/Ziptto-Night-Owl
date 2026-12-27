
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/cleaned")

delivered = pd.read_csv(
    DATA_PATH / "delivered_orders.csv"
)

print("=" * 70)
print("CROSS-SYSTEM DUPLICATE ORDER AUDIT")
print("=" * 70)

# 1. Find repeated order IDs
repeated_ids = (
    delivered["order_id"]
    .value_counts()
)

repeated_ids = repeated_ids[
    repeated_ids > 1
].index

duplicate_rows = delivered[
    delivered["order_id"].isin(repeated_ids)
].copy()

print("\n1. DUPLICATE SUMMARY")

print("Repeated order IDs:", len(repeated_ids))
print("Rows involved:", len(duplicate_rows))


# 2. Check which columns differ within each order ID
columns_to_check = [
    "customer_id",
    "store_id",
    "rider_id",
    "city",
    "created_at_ist",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes",
    "is_test",
    "order_period",
    "since_launch"
]

grouped = duplicate_rows.groupby("order_id")

variation = grouped[columns_to_check].nunique(
    dropna=False
)

# Any column with more than one distinct value means conflict
conflict_mask = variation.gt(1).any(axis=1)

conflicting_ids = variation.index[conflict_mask]
consistent_ids = variation.index[~conflict_mask]

print("\n2. BUSINESS DATA CONSISTENCY")

print("IDs with identical business values:", len(consistent_ids))
print("IDs with conflicting business values:", len(conflicting_ids))

print("\nColumns showing differences:")

for col in columns_to_check:
    count = int((variation[col] > 1).sum())
    print(f"{col}: {count} IDs")


# 3. Source system comparison
print("\n3. SOURCE SYSTEM ANALYSIS")

print(
    duplicate_rows.groupby("order_id")["source_system"]
    .agg(lambda x: ", ".join(sorted(set(x.astype(str)))))
    .value_counts()
    .head(15)
)


# 4. Inspect conflicting records
print("\n4. SAMPLE CONFLICTING RECORDS")

if len(conflicting_ids) > 0:

    sample_ids = list(conflicting_ids[:5])

    print(
        duplicate_rows[
            duplicate_rows["order_id"].isin(sample_ids)
        ][
            [
                "order_id",
                "customer_id",
                "store_id",
                "source_system",
                "created_at",
                "created_at_ist",
                "gmv",
                "discount",
                "delivery_fee",
                "promised_minutes",
                "delivered_minutes"
            ]
        ].sort_values("order_id").to_string(index=False)
    )

else:
    print("No conflicting business records found.")


# 5. Inspect consistent records
print("\n5. SAMPLE CONSISTENT DUPLICATE RECORDS")

if len(consistent_ids) > 0:

    sample_id = consistent_ids[0]

    print(
        duplicate_rows[
            duplicate_rows["order_id"] == sample_id
        ].to_string(index=False)
    )


# 6. Save audit reports
variation.reset_index().to_csv(
    DATA_PATH / "duplicate_order_audit.csv",
    index=False
)

duplicate_rows.to_csv(
    DATA_PATH / "repeated_delivered_orders.csv",
    index=False
)

print("\n6. REPORTS SAVED")

print("duplicate_order_audit.csv")
print("repeated_delivered_orders.csv")

print("\n" + "=" * 70)
print("DUPLICATE AUDIT COMPLETED")
print("=" * 70)
