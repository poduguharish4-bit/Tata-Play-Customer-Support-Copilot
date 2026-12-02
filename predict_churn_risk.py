
import sqlite3
import pandas as pd
import joblib
import os

# 1. Load subscriber data
conn = sqlite3.connect("data/tataplay.db")

df = pd.read_sql_query(
    "SELECT * FROM subscribers",
    conn
)

conn.close()

# 2. Load trained model
model = joblib.load(
    "models/best_churn_model.joblib"
)

# 3. Prepare features
exclude_columns = [
    "subscriber_id",
    "churned",
    "closure_request_logged",
    "next_cycle_recharge_inr"
]

X = df.drop(columns=exclude_columns)

# 4. Predict churn probabilities
probabilities = model.predict_proba(X)[:, 1]

# 5. Create prediction report
results = pd.DataFrame({
    "subscriber_id": df["subscriber_id"],
    "actual_churn": df["churned"],
    "churn_probability": probabilities.round(4),
    "predicted_churn": (probabilities >= 0.5).astype(int)
})

# 6. Assign risk categories
results["risk_category"] = results[
    "churn_probability"
].apply(
    lambda x: "High Risk" if x >= 0.5 else "Low Risk"
)

# 7. Display summary
print("\nCUSTOMER CHURN RISK SUMMARY")
print("-" * 40)

print("\nRisk category distribution:")
print(results["risk_category"].value_counts())

print("\nFirst 10 customer predictions:")
print(results.head(10).to_string(index=False))

# 8. Save results
os.makedirs("reports", exist_ok=True)

results.to_csv(
    "reports/customer_churn_risk.csv",
    index=False
)

print("\nChurn risk predictions completed!")
print("Saved: reports/customer_churn_risk.csv")
