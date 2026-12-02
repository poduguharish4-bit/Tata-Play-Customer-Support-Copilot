
import pandas as pd
import sqlite3
import os

# Create output folders if they do not exist
os.makedirs("data/clean", exist_ok=True)

# --------------------------------------------------
# 1. LOAD RAW DATA
# --------------------------------------------------

subs = pd.read_csv("data/raw/subscribers.csv")
recharges = pd.read_csv("data/raw/recharges.csv")
plans = pd.read_csv("data/raw/plans.csv")

print("Raw data loaded successfully.")

# --------------------------------------------------
# 2. CLEAN SUBSCRIBERS
# --------------------------------------------------

# Remove exact duplicate rows
subs = subs.drop_duplicates().copy()

# Standardize city names
city_mapping = {
    "chennai": "Chennai",
    "madras": "Chennai",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
    "pune": "Pune",
    "kolkata": "Kolkata",
    "calcutta": "Kolkata"
}

subs["city"] = (
    subs["city"].astype(str).str.strip().str.lower()
    .map(city_mapping)
)

# Standardize auto-renew values
subs["auto_renew"] = (
    subs["auto_renew"].astype(str).str.strip().str.lower()
    .map({
        "yes": "Yes",
        "y": "Yes",
        "no": "No",
        "n": "No"
    })
)

# Convert age to numeric and mark impossible ages as missing
subs["age"] = pd.to_numeric(subs["age"], errors="coerce")
subs.loc[(subs["age"] < 10) | (subs["age"] > 100), "age"] = pd.NA

# Convert next-cycle recharge to numeric
subs["next_cycle_recharge_inr"] = pd.to_numeric(
    subs["next_cycle_recharge_inr"], errors="coerce"
)

print("\nSubscriber cleaning completed.")
print("Clean subscriber rows:", len(subs))
print("Distinct subscriber IDs:", subs["subscriber_id"].nunique())
print("\nCity counts:")
print(subs["city"].value_counts())
print("\nAuto-renew counts:")
print(subs["auto_renew"].value_counts())
print("\nMissing values:")
print(subs[["age", "payment_mode", "next_cycle_recharge_inr"]].isna().sum())
print("\nChurn count:", subs["churned"].sum())
print("Churn percentage:", round(subs["churned"].mean() * 100, 2), "%")

# --------------------------------------------------
# 3. CLEAN RECHARGES
# --------------------------------------------------

# Remove exact duplicate recharge rows
recharges = recharges.drop_duplicates().copy()

# Remove recharge rows without a matching subscriber
valid_ids = set(subs["subscriber_id"])
recharges = recharges[
    recharges["subscriber_id"].isin(valid_ids)
].copy()

# Standardize recharge status
recharges["status"] = (
    recharges["status"].astype(str).str.strip().str.lower()
)

# Convert recharge amount to numeric
# This also handles values such as "INR 499"
amount_text = recharges["amount_inr"].astype(str).str.strip()

recharges["amount_inr"] = pd.to_numeric(
    amount_text.str.extract(r"(\d+(?:\.\d+)?)", expand=False),
    errors="coerce"
).astype("float64")

# Rebuild missing/unparseable amounts using subscriber monthly recharge
monthly_amounts = subs.set_index("subscriber_id")["monthly_recharge_inr"]

invalid_amounts = recharges["amount_inr"].isna()
rebuilt_count = int(invalid_amounts.sum())

print("\n--- RECHARGE AMOUNT CHECK ---")
print("Invalid amounts before replacement:", rebuilt_count)

replacement_values = recharges["subscriber_id"].map(monthly_amounts)

recharges["amount_inr"] = recharges["amount_inr"].fillna(
    replacement_values
)

print("Invalid amounts after replacement:", recharges["amount_inr"].isna().sum())
print("Rebuilt amounts:", rebuilt_count)

invalid_amounts = recharges["amount_inr"].isna()
rebuilt_count = int(invalid_amounts.sum())
replacement_values = recharges.loc[
    invalid_amounts, "subscriber_id"
].map(monthly_amounts)

print("\n--- DEBUG INFORMATION ---")
print("Monthly recharge column dtype:", monthly_amounts.dtype)
print("Replacement value types:")
print(replacement_values.map(lambda x: type(x).__name__).value_counts())

print("\nFirst replacement values:")
print(replacement_values.head(10).to_list())

print("\nValues that are lists:")
print(replacement_values[
    replacement_values.map(lambda x: isinstance(x, list))
].head(10))

# Ensure recharge amount is numeric
recharges["amount_inr"] = pd.to_numeric(
    recharges["amount_inr"],
    errors="coerce"
)

# Identify invalid amounts
invalid_amounts = recharges["amount_inr"].isna() | (
    recharges["amount_inr"] <= 0
)

# Replace only invalid amounts
if invalid_amounts.any():
    recharges.loc[invalid_amounts, "amount_inr"] = (
        recharges.loc[invalid_amounts]
        .merge(
            subscribers[["subscriber_id", "monthly_recharge_inr"]],
            on="subscriber_id",
            how="left"
        )["monthly_recharge_inr"]
        .to_numpy()
    )

print("Recharge amount cleaning completed.")

# Parse recharge dates
recharges["recharge_date"] = pd.to_datetime(
    recharges["recharge_date"], errors="coerce"
)

print("\nRecharge cleaning completed.")
print("Clean recharge rows:", len(recharges))
print("Rebuilt amounts:", rebuilt_count)
print("\nRecharge status counts:")
print(recharges["status"].value_counts())

# Successful recharge total
successful_total = recharges.loc[
    recharges["status"] == "success", "amount_inr"
].sum()

print("Successful recharge total:", successful_total)

# --------------------------------------------------
# 4. SAVE CLEAN CSV FILES
# --------------------------------------------------

subs.to_csv("data/clean/subscribers.csv", index=False)
recharges.to_csv("data/clean/recharges.csv", index=False)
plans.to_csv("data/clean/plans.csv", index=False)

print("\nClean CSV files saved successfully.")

# --------------------------------------------------
# 5. SAVE DATA INTO SQLITE DATABASE
# --------------------------------------------------

with sqlite3.connect("data/tataplay.db") as conn:
    subs.to_sql("subscribers", conn, if_exists="replace", index=False)
    recharges.to_sql("recharges", conn, if_exists="replace", index=False)
    plans.to_sql("plans", conn, if_exists="replace", index=False)

print("SQLite database created: data/tataplay.db")
print("\nPART A DATA CLEANING COMPLETED.")
