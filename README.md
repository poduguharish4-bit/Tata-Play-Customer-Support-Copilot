# Tata Play Customer Support Copilot

## 1. Project Overview

Tata Play Customer Support Copilot is an AI-powered customer support application designed to improve customer service through data analytics, machine learning, and intelligent automation.

The system analyzes customer complaints, retrieves subscriber information, predicts customer churn risk, and provides personalized support recommendations.

The main objective is to improve customer satisfaction, identify customers who may discontinue their subscriptions, and help customer support teams make better decisions.

## 2. Project Objectives

- Analyze customer subscription data.
- Clean and preprocess customer datasets.
- Predict customer churn using Machine Learning.
- Segment customers based on their characteristics.
- Analyze customer behavior and subscription patterns.
- Retrieve subscriber details using Subscriber ID.
- Understand customer complaints and provide relevant support recommendations.
- Improve customer retention through intelligent customer support.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Data processing and analysis |
| NumPy | Numerical operations |
| Scikit-learn | Machine Learning |
| SQLite | Database management |
| Joblib | Saving and loading trained models |
| VS Code | Development environment |
| Git & GitHub | Version control and project hosting |

## 4. Project Features

### A. Customer Data Generation
Generates sample Tata Play subscriber information for analysis and model development.

### B. Data Cleaning
Cleans customer data, handles missing values, and prepares datasets for analysis.

### C. Churn Prediction
Uses Machine Learning to predict the probability of customer churn and categorizes subscribers into Low Risk and High Risk.

### D. Customer Analytics
Analyzes subscriber information and identifies useful business insights.

### E. Customer Segmentation
Groups customers based on their characteristics and subscription behavior.

### F. Customer Support Copilot
Accepts a Subscriber ID and customer complaint, retrieves customer information, and generates personalized support recommendations.

## 5. Project Structure

```text
Tata-Play-Customer-Support-Copilot/
│
├── data/
│   └── Customer datasets and database
│
├── models/
│   └── Trained machine learning models
│
├── reports/
│   └── Analysis reports and outputs
│
├── generate_data.py
├── clean_data.py
├── audit_data.py
├── churn_prediction.py
├── customer_analytics.py
├── customer_segmentation.py
├── customer_support_copilot.py
├── mock_llm.py
│
├── .gitignore
└── README.md
```

## 6. Installation and Setup

### Step 1: Clone the repository

```bash
git clone https://github.com/poduguharish4-bit/Tata-Play-Customer-Support-Copilot.git
```

### Step 2: Open the project folder

```bash
cd Tata-Play-Customer-Support-Copilot
```

### Step 3: Create a virtual environment

```bash
python -m venv .venv
```

### Step 4: Activate the virtual environment

Windows PowerShell:

```bash
.venv\Scripts\Activate
```

### Step 5: Install required libraries

```bash
pip install pandas numpy scikit-learn joblib
```

## 7. Running the Project

Run the Python scripts in the required workflow order.

```bash
python generate_data.py
python clean_data.py
python audit_data.py
```

Run the analytics and machine learning scripts:

```bash
python customer_analytics.py
python customer_segmentation.py
python churn_prediction.py
```

Start the customer support application:

```bash
python customer_support_copilot.py
```

Note: Ensure that the required datasets, database, and trained model files are generated before running dependent scripts.

## 8. Sample Application Output

```text
=======================================================
       TATA PLAY CUSTOMER SUPPORT COPILOT
=======================================================

Enter Subscriber ID: TP01119

Enter customer support complaint:
I want to cancel my subscription

=======================================================
CUSTOMER PROFILE
=======================================================

Subscriber ID: TP01119
City: Chennai
Plan: Standard
Tenure: 16 months

=======================================================
CUSTOMER SUPPORT RECOMMENDATION
=======================================================
```

The application retrieves subscriber information and processes the customer's complaint to provide relevant support recommendations.

## 9. Benefits

- Helps identify customers at risk of leaving.
- Improves customer service efficiency.
- Provides data-driven business insights.
- Supports customer retention strategies.
- Reduces manual customer data analysis.
- Provides personalized customer support.

## 10. Future Enhancements

- Integrate a real Large Language Model (LLM).
- Develop a web-based customer support dashboard.
- Add real-time customer complaint classification.
- Integrate automated chatbot functionality.
- Connect with live customer databases.
- Improve churn prediction accuracy.

## 11. Conclusion

The Tata Play Customer Support Copilot combines customer analytics, machine learning, and AI-powered support to improve customer relationship management.

It helps businesses understand customer behavior, predict churn risk, and provide personalized support recommendations.

## 12. Author

**Harish**

GitHub: https://github.com/poduguharish4-bit

---

**Project:** Tata Play Customer Support Copilot  
**Domain:** Artificial Intelligence, Machine Learning and Customer Analytics  
**Language:** Python
