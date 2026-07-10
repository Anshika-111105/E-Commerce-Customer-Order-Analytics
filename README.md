# E-Commerce Customer & Order Analytics

## Overview
An end-to-end exploratory data analysis of customer purchasing behavior using the Instacart
Market Basket Analysis dataset. Answers business questions on peak shopping windows,
department performance, basket composition, and customer loyalty using a ~750k-row
user-level sample (full order history preserved per sampled user).

## Problem Statement
Management wants to understand:
- Which products and departments generate the most order activity
- Which days and hours see peak order volume
- Which customers purchase most frequently, and what distinguishes high-value customers
- How ordering patterns change over time

## Dataset
**Instacart Market Basket Analysis** ([Kaggle](https://www.kaggle.com/competitions/instacart-market-basket-analysis/data))
- `orders.csv`, `order_products__prior.csv`, `products.csv`, `aisles.csv`, `departments.csv`
- Full dataset: 32M+ transaction records. This analysis uses a ~750k-row sample
  (7.5% of users, full order history preserved) for local development — see
  `notebooks/01_pandas_mastery.ipynb` Phase 0.5 for sampling methodology.

## Technologies
Python · Pandas · NumPy · Matplotlib · Seaborn · Jupyter

## Installation
```bash
python -m venv venv
source venv/bin/activate   # venv\Scripts\activate on Windows
pip install -r requirements.txt
```

## Project Workflow
1. Data Loading
2. Data Cleaning
3. Memory Optimization
4. Data Integration (merging)
5. Exploratory Data Analysis (GroupBy)
6. Pivot Tables
7. Feature Engineering
8. Apply vs Vectorization
9. Rolling Window Analysis
10. Business Insights

## Key Insights
See [`insights.md`](insights.md) for the full write-up. Headline findings:
- _[Fill in after running the notebook — peak day/hour, top department, avg basket size, reorder rate]_

## Future Improvements
- RFM customer segmentation
- Market basket / association rule mining (Apriori)
- Demand forecasting on daily order volume
- Customer lifetime value modeling
- Reorder prediction using `order_products__train.csv`