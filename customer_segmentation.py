
import sqlite3
import pandas as pd

from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.cluster import KMeans

# Connect to database
conn = sqlite3.connect("data/tataplay.db")

# Load subscriber data
df = pd.read_sql_query(
    "SELECT * FROM subscribers",
    conn
)

conn.close()

print("Subscriber data loaded:", len(df))


# Features for customer segmentation
numeric_features = [
    "tenure_months",
    "age",
    "monthly_recharge_inr",
    "hours_watched_per_week",
    "hd_hours_per_week",
    "sports_hours_per_week",
    "channels_watched",
    "support_calls_90d",
    "add_on_count"
]

categorical_features = [
    "auto_renew",
    "payment_mode"
]

# Separate features
X = df[numeric_features + categorical_features]

# Numeric preprocessing
numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

# Categorical preprocessing
categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

# Combine preprocessing
preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_features),
    ("categorical", categorical_pipeline, categorical_features)
])

# Transform customer data
X_processed = preprocessor.fit_transform(X)

# Apply K-Means
kmeans = KMeans(
    n_clusters=4,
    random_state=42,
    n_init=10
)

df["customer_segment"] = kmeans.fit_predict(X_processed)

print("\nCustomer segmentation completed!")


# Customer segment counts
print("\nCUSTOMER SEGMENT DISTRIBUTION")
print(df["customer_segment"].value_counts().sort_index())


# Customer segment profiles
profile = df.groupby("customer_segment").agg(
    total_customers=("subscriber_id", "count"),
    avg_tenure=("tenure_months", "mean"),
    avg_recharge=("monthly_recharge_inr", "mean"),
    avg_viewing_hours=("hours_watched_per_week", "mean"),
    avg_support_calls=("support_calls_90d", "mean"),
    churn_rate=("churned", "mean")
).round(2)

profile["churn_rate"] = (profile["churn_rate"] * 100).round(2)

print("\nCUSTOMER SEGMENT PROFILES")
print(profile.to_string())


# Save segmented customer data
df.to_csv(
    "data/customer_segments.csv",
    index=False
)

profile.to_csv(
    "data/segment_profiles.csv"
)

print("\nFiles saved successfully:")
print("1. data/customer_segments.csv")
print("2. data/segment_profiles.csv")
