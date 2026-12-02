
import pandas as pd
import matplotlib.pyplot as plt
import os

# Load model comparison results
df = pd.read_csv("reports/model_comparison.csv")

os.makedirs("reports", exist_ok=True)

# 1. Model Accuracy Comparison
plt.figure(figsize=(8, 5))
plt.bar(df["Model"], df["Accuracy"])
plt.title("Model Accuracy Comparison")
plt.ylabel("Accuracy")
plt.ylim(0, 1)
plt.savefig("reports/model_accuracy.png")
plt.show()

# 2. F1 Score Comparison
plt.figure(figsize=(8, 5))
plt.bar(df["Model"], df["F1 Score"])
plt.title("Model F1 Score Comparison")
plt.ylabel("F1 Score")
plt.ylim(0, 1)
plt.savefig("reports/model_f1_score.png")
plt.show()

# 3. ROC AUC Comparison
plt.figure(figsize=(8, 5))
plt.bar(df["Model"], df["ROC AUC"])
plt.title("ROC AUC Comparison")
plt.ylabel("ROC AUC")
plt.ylim(0, 1)
plt.savefig("reports/model_roc_auc.png")
plt.show()

print("Model performance charts generated!")
print("Check the reports folder.")
