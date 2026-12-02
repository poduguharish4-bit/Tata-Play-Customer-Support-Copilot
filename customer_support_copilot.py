import traceback
import sqlite3
import json
import pandas as pd
import mock_llm

# -------------------------------------------------
# 1. CONFIGURATION
# -------------------------------------------------

DB_PATH = "data/tataplay.db"
RISK_PATH = "reports/customer_churn_risk.csv"
POLICY_PATH = "data/policies/"

MODEL_NAME = "mock-support-model"


# -------------------------------------------------
# 2. MOCK LLM API CALL
# -------------------------------------------------

def call_llm(system_prompt, user_prompt):

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0,
        "max_tokens": 300
    }

    for attempt in range(3):

        response = mock_llm.post(
            mock_llm.URL,
            headers={
                "Authorization": "Bearer local-demo"
            },
            json=payload
        )

        if response.status_code == 429:
            continue

        if response.status_code != 200:
            raise RuntimeError(response.text)

        return response.json()["choices"][0]["message"]["content"]

    raise RuntimeError("LLM request failed after retries.")


# -------------------------------------------------
# 3. CUSTOMER LOOKUP
# -------------------------------------------------

def get_customer(subscriber_id):

    conn = sqlite3.connect(DB_PATH)

    query = """
    SELECT
        s.*,
        p.plan_name,
        p.monthly_price_inr,
        p.hd_included,
        p.channel_count
    FROM subscribers s
    LEFT JOIN plans p
        ON s.plan_id = p.plan_id
    WHERE s.subscriber_id = ?
    """

    customer = pd.read_sql_query(
        query, conn, params=(subscriber_id,)
    )

    if customer.empty:
        conn.close()
        return None

    recharge_query = """
    SELECT
        COUNT(*) AS total_recharges,
        SUM(CASE WHEN LOWER(status) = 'failed'
            THEN 1 ELSE 0 END) AS failed_recharges,
        SUM(amount_inr) AS total_recharge_amount
    FROM recharges
    WHERE subscriber_id = ?
    """

    recharge = pd.read_sql_query(
        recharge_query,
        conn,
        params=(subscriber_id,)
    )

    conn.close()

    return {
        "profile": customer.iloc[0].to_dict(),
        "recharges": recharge.iloc[0].fillna(0).to_dict()
    }


# -------------------------------------------------
# 4. CUSTOMER CHURN RISK
# -------------------------------------------------

def get_churn_risk(subscriber_id):

    risk_df = pd.read_csv(RISK_PATH)

    result = risk_df[
        risk_df["subscriber_id"] == subscriber_id
    ]

    if result.empty:
        return None

    return result.iloc[0].to_dict()


# -------------------------------------------------
# 5. TICKET CLASSIFICATION
# -------------------------------------------------

def classify_ticket(ticket):

    system = """
    TICKET CLASSIFIER.
    Classify the customer ticket.
    Return only the label.
    """

    return call_llm(system, ticket)


# -------------------------------------------------
# 6. TICKET INFORMATION EXTRACTION
# -------------------------------------------------

def extract_ticket(ticket):

    system = """
    TICKET EXTRACTOR.
    Extract the required ticket information.
    Return valid JSON only.
    """

    result = call_llm(system, ticket)

    try:
        return json.loads(result)

    except json.JSONDecodeError:

        # Retry extraction after a validation error
        retry_prompt = (
            ticket +
            "\nVALIDATION ERROR: Return valid JSON only."
        )

        result = call_llm(system, retry_prompt)

        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return {"error": "Ticket extraction failed"}


# -------------------------------------------------
# 7. POLICY ASSISTANT
# -------------------------------------------------

def get_policy_file(category):

    policy_files = {
        "billing": "recharge_and_refund_policy.txt",
        "signal": "technical_support_policy.txt",
        "plan_change": "plan_change_policy.txt",
        "cancellation": "cancellation_policy.txt"
    }

    return policy_files.get(
        category,
        "recharge_and_refund_policy.txt"
    )


def answer_policy_question(category, question):

    filename = get_policy_file(category)

    with open(
        POLICY_PATH + filename,
        "r",
        encoding="utf-8"
    ) as file:
        context = file.read()

    system = """
    POLICY ASSISTANT.
    Answer only using the supplied context.
    Do not invent information.
    """

    user = (
        "CONTEXT:\n" + context +
        "\nQUESTION:\n" + question
    )

    return call_llm(system, user)


# -------------------------------------------------
# 8. RETENTION RECOMMENDATION
# -------------------------------------------------

def generate_retention_brief(
    subscriber_id,
    risk,
    customer,
    recharges,
    closure_requested=False
):

    risk_band = (
        "High"
        if risk["risk_category"] == "High Risk"
        else "Low"
    )

    tenure = int(customer.get("tenure_months", 0))
    failed = int(recharges.get("failed_recharges", 0))

    policy_files = [
        "retention_offers_policy.txt"
    ]

    policy_context = ""

    for filename in policy_files:

        with open(
            POLICY_PATH + filename,
            "r",
            encoding="utf-8"
        ) as file:

            policy_context += (
                "\n[" + filename + "]\n" +
                file.read()
            )

    prompt = f"""
subscriber_id: {subscriber_id}
risk_band: {risk_band}
tenure_months: {tenure}
failed_recharges_6m: {failed}
closure_requested: {closure_requested}
POLICY CONTEXT:
{policy_context}
"""

    system = """
    RETENTION BRIEF.
    Generate a recommendation using only the supplied policy.
    Return JSON only.
    """

    result = call_llm(system, prompt)

    try:
        return json.loads(result)

    except json.JSONDecodeError:
        return {
            "error": "Unable to generate retention recommendation"
        }


# -------------------------------------------------
# 9. MAIN CUSTOMER SUPPORT COPILOT
# -------------------------------------------------

def run_copilot():

    print("\n" + "=" * 55)
    print("       TATA PLAY CUSTOMER SUPPORT COPILOT")
    print("=" * 55)

    subscriber_id = input(
        "\nEnter Subscriber ID (example TP01119): "
    ).strip().upper()

    ticket = input(
        "\nEnter customer support complaint: "
    ).strip()

    # Customer lookup
    data = get_customer(subscriber_id)

    if data is None:
        print("\nCustomer not found!")
        return

    customer = data["profile"]
    recharges = data["recharges"]

    # Churn lookup
    risk = get_churn_risk(subscriber_id)

    if risk is None:
        print("\nChurn prediction not found!")
        return

    # Ticket classification
    category = classify_ticket(ticket)

    # Ticket extraction
    extracted = extract_ticket(
        ticket + " Subscriber ID: " + subscriber_id
    )

    # Policy answer
    policy_answer = answer_policy_question(
        category,
        ticket
    )

    # Retention recommendation
    retention = generate_retention_brief(
        subscriber_id,
        risk,
        customer,
        recharges
    )

    # Display results
    print("\n" + "=" * 55)
    print("CUSTOMER PROFILE")
    print("=" * 55)

    print("Subscriber ID:", subscriber_id)
    print("City:", customer["city"])
    print("Plan:", customer["plan_name"])
    print("Tenure:", customer["tenure_months"], "months")
    print("Monthly Recharge:",
          customer["monthly_recharge_inr"])
    print("Auto Renew:", customer["auto_renew"])

    print("\nRecharge Information")
    print("Total Recharges:", recharges["total_recharges"])
    print("Failed Recharges:", recharges["failed_recharges"])

    print("\n" + "=" * 55)
    print("CHURN RISK ANALYSIS")
    print("=" * 55)

    print("Risk Category:", risk["risk_category"])
    print(
        "Churn Probability:",
        f"{risk['churn_probability']:.2%}"
    )

    print("\n" + "=" * 55)
    print("TICKET ANALYSIS")
    print("=" * 55)

    print("Category:", category)
    print("Extracted Information:", extracted)

    print("\n" + "=" * 55)
    print("POLICY-BASED SUPPORT RESPONSE")
    print("=" * 55)

    print(policy_answer)

    print("\n" + "=" * 55)
    print("RETENTION RECOMMENDATION")
    print("=" * 55)

    print(json.dumps(retention, indent=4))

    print("\n" + "=" * 55)
    print("CUSTOMER SUPPORT ANALYSIS COMPLETED")
    print("=" * 55)


# -------------------------------------------------
# 10. PROGRAM EXECUTION
# -------------------------------------------------

if __name__ == "__main__":

    try:
        mock_llm.reset()
        run_copilot()

    except Exception as e:
        import traceback
        traceback.print_exc()

