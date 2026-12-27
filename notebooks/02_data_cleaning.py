
import pandas as pd
import json
from pathlib import Path

# =====================================================
# 1. PROJECT PATHS
# =====================================================

BASE_PATH = Path("data/raw/1797833337810-zippto_night_owl_v1.1")
OUTPUT_PATH = Path("data/cleaned")

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("ZIPTTO NIGHT OWL - DATA CLEANING PIPELINE")
print("=" * 65)


# =====================================================
# 2. LOAD RAW ORDERS
# =====================================================

orders = pd.read_csv(BASE_PATH / "orders.csv")

raw_count = len(orders)

# IMPORTANT: Calculate UTC count on original raw data
raw_utc_timestamp_count = int(
    orders["created_at"]
    .astype(str)
    .str.strip()
    .str.endswith("Z")
    .sum()
)

print("\nSTEP 1: RAW DATA")
print("Total raw rows:", raw_count)
print("Raw UTC timestamp rows:", raw_utc_timestamp_count)


# =====================================================
# 3. REMOVE EXACT DUPLICATES
# =====================================================

duplicate_count = int(orders.duplicated().sum())

orders = orders.drop_duplicates().copy()

print("\nSTEP 2: DUPLICATE REMOVAL")
print("Exact duplicate rows removed:", duplicate_count)


# =====================================================
# 4. REMOVE TEST ORDERS
# =====================================================

test_count = int(orders["is_test"].sum())

orders = orders[
    orders["is_test"] == False
].copy()

print("\nSTEP 3: TEST ORDER REMOVAL")
print("Test rows excluded:", test_count)


# =====================================================
# 5. STANDARDIZE CITY NAMES
# =====================================================

city_mapping = {
    "bombay": "Mumbai",
    "mumbai": "Mumbai",

    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",

    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",

    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

orders["city"] = (
    orders["city"]
    .astype("string")
    .str.strip()
    .str.lower()
    .map(city_mapping)
)

print("\nSTEP 4: CITY STANDARDIZATION")
print(orders["city"].value_counts(dropna=False))


# =====================================================
# 6. UTC TO IST TIMESTAMP CONVERSION
# =====================================================

raw_timestamps = (
    orders["created_at"]
    .astype(str)
    .str.strip()
)

utc_mask = raw_timestamps.str.endswith("Z")
utc_count = int(utc_mask.sum())

naive_mask = ~utc_mask

# Store all converted timestamps as timezone-naive IST values
orders["created_at_ist"] = pd.Series(
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns]"
)

# Convert UTC timestamps to IST
utc_dates = pd.to_datetime(
    raw_timestamps[utc_mask],
    utc=True,
    errors="coerce"
).dt.tz_convert(
    "Asia/Kolkata"
).dt.tz_localize(None)

orders.loc[
    utc_mask,
    "created_at_ist"
] = utc_dates

# Naive timestamps are already in IST
local_dates = pd.to_datetime(
    raw_timestamps[naive_mask],
    format="mixed",
    errors="coerce"
)

orders.loc[
    naive_mask,
    "created_at_ist"
] = local_dates

invalid_timestamp_count = int(
    orders["created_at_ist"].isna().sum()
)

print("\nSTEP 5: TIMESTAMP CONVERSION")
print("UTC timestamps after cleaning:", utc_count)
print("Naive timestamps:", int(naive_mask.sum()))
print("Invalid timestamps:", invalid_timestamp_count)


# =====================================================
# 7. CREATE DATE AND HOUR COLUMNS
# =====================================================

orders["order_date"] = orders["created_at_ist"].dt.date

orders["order_hour"] = orders["created_at_ist"].dt.hour

orders["order_period"] = "Day"

orders.loc[
    orders["order_hour"].between(0, 3),
    "order_period"
] = "Night"


# =====================================================
# 8. LAUNCH DATE CLASSIFICATION
# =====================================================

launch_date = pd.Timestamp("2026-09-28").date()

orders["since_launch"] = (
    orders["order_date"] >= launch_date
)

print("\nSTEP 6: NIGHT / DAY CLASSIFICATION")

print(orders["order_period"].value_counts(dropna=False))

print(
    "Since launch rows:",
    int(orders["since_launch"].sum())
)


# =====================================================
# 9. SEPARATE ORDER STATUSES
# =====================================================

delivered = orders[
    orders["status"] == "DELIVERED"
].copy()

refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

cancelled = orders[
    orders["status"] == "CANCELLED"
].copy()

print("\nSTEP 7: STATUS SEPARATION")

print("Delivered rows:", len(delivered))
print("Refund rows:", len(refunds))
print("Cancelled rows:", len(cancelled))


# =====================================================
# 10. SAVE CLEANED ORDER FILES
# =====================================================

orders.to_csv(
    OUTPUT_PATH / "cleaned_orders_all.csv",
    index=False
)

delivered.to_csv(
    OUTPUT_PATH / "delivered_orders.csv",
    index=False
)

refunds.to_csv(
    OUTPUT_PATH / "refunds.csv",
    index=False
)

cancelled.to_csv(
    OUTPUT_PATH / "cancelled_orders.csv",
    index=False
)


# =====================================================
# 11. CLEAN DIMENSION FILES
# =====================================================

dimension_files = [
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv"
]

for filename in dimension_files:

    df = pd.read_csv(BASE_PATH / filename)

    if "city" in df.columns:

        df["city"] = (
            df["city"]
            .astype("string")
            .str.strip()
            .str.lower()
            .map(city_mapping)
        )

    df.to_csv(
        OUTPUT_PATH / filename,
        index=False
    )


# =====================================================
# 12. COPY COST SHEET
# =====================================================

with open(
    BASE_PATH / "cost_sheet.json",
    "r",
    encoding="utf-8"
) as file:

    cost_sheet = json.load(file)

with open(
    OUTPUT_PATH / "cost_sheet.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        cost_sheet,
        file,
        indent=4
    )


# =====================================================
# 13. FINAL CLEANING SUMMARY
# =====================================================

print("\n" + "=" * 65)
print("FINAL DATA CLEANING SUMMARY")
print("=" * 65)

print("Raw rows:", raw_count)
print("Exact duplicates removed:", duplicate_count)
print("Test rows excluded:", test_count)
print("Remaining rows:", len(orders))

print("Delivered rows:", len(delivered))
print("Refund rows:", len(refunds))
print("Cancelled rows:", len(cancelled))

# This is the correct raw count for Question 11
print(
    "Raw UTC timestamp rows (Q11):",
    raw_utc_timestamp_count
)

print(
    "UTC timestamp rows after cleaning:",
    utc_count
)

print("Invalid timestamps:", invalid_timestamp_count)

print("\nGenerated cleaned files:")

for file in sorted(OUTPUT_PATH.iterdir()):
    print("-", file.name)

print("\nDATA CLEANING COMPLETED SUCCESSFULLY!")
print("=" * 65)
