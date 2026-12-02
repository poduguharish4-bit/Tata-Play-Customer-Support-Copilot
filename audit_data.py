
import pandas as pd
import re

# Load the original raw datasets
subs = pd.read_csv("data/raw/subscribers.csv")
recharges = pd.read_csv("data/raw/recharges.csv")

def audit_table(df, name):
    """Display shape, data types and missing values for a dataset."""
    print(f"\n{'=' * 60}")
    print(f"AUDIT: {name}")
    print(f"{'=' * 60}")

    print("\nShape (rows, columns):")
    print(df.shape)

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    missing = pd.DataFrame({
        "Missing Count": df.isna().sum(),
        "Missing Percentage": (df.isna().mean() * 100).round(2)
    })
    print(missing.to_string())

    print("\nExact duplicate rows:")
    print(df.duplicated().sum())


# Audit both datasets
audit_table(subs, "SUBSCRIBERS")
audit_table(recharges, "RECHARGES")

# Additional subscriber checks
print("\n" + "=" * 60)
print("SUBSCRIBER CHECKS")
print("=" * 60)

print("Distinct subscriber IDs:", subs["subscriber_id"].nunique())
print("Blank age values:", subs["age"].isna().sum())
print("Ages outside 10-100:",
      ((pd.to_numeric(subs["age"], errors="coerce") < 10) |
       (pd.to_numeric(subs["age"], errors="coerce") > 100)).sum())
print("Blank payment modes:", subs["payment_mode"].isna().sum())
print("Distinct raw city spellings:", subs["city"].nunique())
print("Distinct raw auto_renew spellings:", subs["auto_renew"].nunique())
print("Blank next-cycle recharge values:",
      subs["next_cycle_recharge_inr"].isna().sum())

# Additional recharge checks
print("\n" + "=" * 60)
print("RECHARGE CHECKS")
print("=" * 60)

print("Distinct recharge IDs:", recharges["recharge_id"].nunique())
print("Distinct raw status spellings:", recharges["status"].nunique())

amounts = recharges["amount_inr"].astype(str).str.strip()
plain_numbers = amounts.str.fullmatch(r"\d+(\.\d+)?")
print("Amounts that are not plain numbers:", (~plain_numbers).sum())

# Find recharge records whose subscriber ID is absent
orphan_rows = recharges[
    ~recharges["subscriber_id"].isin(subs["subscriber_id"])
]
print("Orphan recharge rows:", len(orphan_rows))

print("\nAudit completed successfully.")
