
import sqlite3
import pandas as pd

conn = sqlite3.connect("data/tataplay.db")

def analyze(title, query):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    df = pd.read_sql_query(query, conn)
    print(df.to_string(index=False))


# 1. Churn by auto-renew status
analyze(
    "CHURN BY AUTO RENEW",
    """
    SELECT
        auto_renew,
        COUNT(*) AS total_customers,
        SUM(churned) AS churned_customers,
        ROUND(AVG(churned) * 100, 2) AS churn_percentage
    FROM subscribers
    GROUP BY auto_renew;
    """
)


# 2. Churn by customer tenure
analyze(
    "CHURN BY TENURE",
    """
    SELECT
        CASE
            WHEN tenure_months <= 6 THEN '0-6 Months'
            WHEN tenure_months <= 12 THEN '7-12 Months'
            WHEN tenure_months <= 24 THEN '13-24 Months'
            ELSE 'Above 24 Months'
        END AS tenure_group,
        COUNT(*) AS total_customers,
        SUM(churned) AS churned_customers,
        ROUND(AVG(churned) * 100, 2) AS churn_percentage
    FROM subscribers
    GROUP BY tenure_group
    ORDER BY MIN(tenure_months);
    """
)


# 3. Churn by support calls
analyze(
    "CHURN BY SUPPORT CALLS",
    """
    SELECT
        CASE
            WHEN support_calls_90d = 0 THEN 'No Calls'
            WHEN support_calls_90d <= 2 THEN '1-2 Calls'
            ELSE '3 or More Calls'
        END AS support_group,
        COUNT(*) AS total_customers,
        SUM(churned) AS churned_customers,
        ROUND(AVG(churned) * 100, 2) AS churn_percentage
    FROM subscribers
    GROUP BY support_group;
    """
)


# 4. Churn by closure request
analyze(
    "CHURN BY CLOSURE REQUEST",
    """
    SELECT
        closure_request_logged,
        COUNT(*) AS total_customers,
        SUM(churned) AS churned_customers,
        ROUND(AVG(churned) * 100, 2) AS churn_percentage
    FROM subscribers
    GROUP BY closure_request_logged;
    """
)


# 5. Churn by payment mode
analyze(
    "CHURN BY PAYMENT MODE",
    """
    SELECT
        COALESCE(payment_mode, 'Unknown') AS payment_mode,
        COUNT(*) AS total_customers,
        SUM(churned) AS churned_customers,
        ROUND(AVG(churned) * 100, 2) AS churn_percentage
    FROM subscribers
    GROUP BY payment_mode;
    """
)


# 6. Customer viewing behaviour
analyze(
    "CUSTOMER VIEWING BEHAVIOUR",
    """
    SELECT
        ROUND(AVG(hours_watched_per_week), 2) AS avg_hours_watched,
        ROUND(AVG(hd_hours_per_week), 2) AS avg_hd_hours,
        ROUND(AVG(sports_hours_per_week), 2) AS avg_sports_hours,
        ROUND(AVG(channels_watched), 2) AS avg_channels_watched
    FROM subscribers;
    """
)

conn.close()

print("\nCUSTOMER ANALYTICS COMPLETED SUCCESSFULLY.")
