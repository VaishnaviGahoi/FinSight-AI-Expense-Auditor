# 🧾 FinSight: AI Expense Auditor

**FinSight** is an AI-powered financial tool designed to automate expense reporting and policy enforcement. 

It solves the "end-of-month receipt nightmare" by allowing bulk uploads of mixed receipt images. The system uses **Google Gemini Flash** to extract line-item data, validate math, and automatically flag policy violations (e.g., alcohol, non-business items).

## 🚀 Key Features
* **Batch Processing:** Upload 20+ receipts at once; get one consolidated report.
* **Smart Fraud Detection:** Automatically flags specific line items (like Alcohol) while approving legitimate ones (like Food).
* **Math Validation:** Cross-checks line item sums against the receipt total to detect errors.
* **Visual Analytics:** Interactive spending breakdown by category.

## 🛠️ Tech Stack
* **AI Model:** Google Gemini 1.5 Flash (Vision Capability)
* **Framework:** Streamlit (Python)
* **Data Processing:** Pandas, JSON