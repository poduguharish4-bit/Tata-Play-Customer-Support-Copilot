
import sqlite3
import pandas as pd

# Connect to database
conn = sqlite3.connect("data/tataplay.db")

def run_query(title, query):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    df = pd.read_sql_query(query, conn)
    print(df.to_string(index=False))


# 1. Total subscribers
run_query(
    "1. TOTAL SUBSCRIBERS",
    """
    SELECT COUNT(*) AS total_subscribers
    FROM subscribers;
    """
)

# 2. City-wise subscriber distribution
run_query(
    "2. CITY-WISE SUBSCRIBERS",
    """
    SELECT city, COUNT(*) AS total_subscribers
    FROM subscribers
    GROUP BY city
    ORDER BY total_subscribers DESC;
    """
)

# 3. Recharge status analysis
run_query(
    "3. RECHARGE STATUS",
    """
    SELECT
        status,
        COUNT(*) AS total_recharges,
        ROUND(SUM(amount_inr), 2) AS total_amount
    FROM recharges
    GROUP BY status
    ORDER BY total_recharges DESC;
    """
)

# 4. Successful monthly recharge revenue
run_query(
    "4. MONTHLY RECHARGE REVENUE",
    """
    SELECT
        SUBSTR(recharge_date, 1, 7) AS recharge_month,
        COUNT(*) AS successful_recharges,
        ROUND(SUM(amount_inr), 2) AS revenue_inr
    FROM recharges
    WHERE LOWER(status) = 'success'
    GROUP BY SUBSTR(recharge_date, 1, 7)
    ORDER BY recharge_month;
    """
)

# 5. Churn analysis
run_query(
    "5. CUSTOMER CHURN ANALYSIS",
    """
    SELECT
        COUNT(*) AS total_subscribers,
        SUM(churned) AS churned_subscribers,
        COUNT(*) - SUM(churned) AS active_subscribers,
        ROUND(AVG(churned) * 100, 2) AS churn_percentage
    FROM subscribers;
    """
)

# 6. City-wise churn analysis
run_query(
    "6. CITY-WISE CHURN ANALYSIS",
    """
    SELECT
        city,
        COUNT(*) AS total_subscribers,
        SUM(churned) AS churned_subscribers,
        ROUND(AVG(churned) * 100, 2) AS churn_percentage
    FROM subscribers
    GROUP BY city
    ORDER BY churn_percentage DESC;
    """
)

# 7. Plan-wise subscriber analysis
run_query(
    "7. PLAN-WISE SUBSCRIBERS",
    """
    SELECT
        p.plan_name,
        COUNT(s.subscriber_id) AS total_subscribers
    FROM subscribers s
    JOIN plans p
        ON s.plan_id = p.plan_id
    GROUP BY p.plan_name
    ORDER BY total_subscribers DESC;
    """
)

conn.close()

print("\nSQL ANALYSIS COMPLETED SUCCESSFULLY.")
