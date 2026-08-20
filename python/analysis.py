import os
import pandas as pd
import numpy as np

def main():
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
    CHARTS_DIR = os.path.join(BASE_DIR, "outputs", "charts")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    # File paths
    orders_path = os.path.join(PROCESSED_DIR, "engineered_orders.csv")
    items_path = os.path.join(PROCESSED_DIR, "cleaned_order_products.csv")
    products_path = os.path.join(PROCESSED_DIR, "cleaned_products.csv")
    aisles_path = os.path.join(PROCESSED_DIR, "cleaned_aisles.csv")
    depts_path = os.path.join(PROCESSED_DIR, "cleaned_departments.csv")

    # Load cleaned data
    orders = pd.read_csv(orders_path)
    items = pd.read_csv(items_path)
    products = pd.read_csv(products_path)
    aisles = pd.read_csv(aisles_path)
    depts = pd.read_csv(depts_path)

    print("--- Phase 7: Data Integration & Aggregation ---")

    # Merge lookup tables
    products_full = products.merge(aisles, on="aisle_id", how="left").merge(depts, on="department_id", how="left")
    order_items = items.merge(products_full, on="product_id", how="left")
    
    # Save full integrated orders item level table for BI dashboards
    integrated_items_path = os.path.join(PROCESSED_DIR, "integrated_order_items.csv")
    order_items.to_csv(integrated_items_path, index=False)
    print(f"Saved integrated order items to {integrated_items_path}")

    # Compute key metrics
    reorder_rate = order_items["reordered"].mean()
    top_departments = order_items.groupby("department", observed=True)["order_id"].nunique().sort_values(ascending=False)
    peak_dow = orders["order_dow"].value_counts().idxmax()
    peak_hour = orders["order_hour_of_day"].value_counts().idxmax()

    print(f"Total sampled orders: {len(orders):,}")
    print(f"Total sampled users: {orders['user_id'].nunique():,}")
    print(f"Average basket size: {orders['basket_size'].mean():.2f}")
    print(f"Overall reorder rate: {reorder_rate:.3%}")
    print(f"Repeat customer share: {orders['is_repeat_customer'].mean():.3%}")
    print(f"Peak order Day of Week (0-indexed): {peak_dow}")
    print(f"Peak order hour: {peak_hour}:00")
    print(f"Top department: {top_departments.index[0]} ({top_departments.iloc[0]} unique orders)")

    print("\n--- Phase 8: Rolling Window Analysis (Synthetic Calendar Time) ---")
    
    # Build synthetic time axis per customer
    orders_sorted = orders.sort_values(["user_id", "order_number"]).copy()
    orders_sorted["days_since_prior_order_clean"] = orders_sorted["days_since_prior_order"].fillna(0)
    orders_sorted["cum_days"] = orders_sorted.groupby("user_id")["days_since_prior_order_clean"].cumsum()

    # Aggregate orders per day on this synthetic time axis
    daily_orders = orders_sorted.groupby("cum_days").size().rename("order_count").sort_index()
    rolling_7d_avg = daily_orders.rolling(window=7, min_periods=1).mean()

    # Customer level rolling basket size avg
    orders_sorted["rolling_basket_avg"] = (
        orders_sorted.groupby("user_id")["basket_size"]
        .transform(lambda s: s.rolling(window=3, min_periods=1).mean())
    )

    # Save rolled dataset
    rolled_path = os.path.join(PROCESSED_DIR, "rolled_orders.csv")
    orders_sorted.to_csv(rolled_path, index=False)
    print(f"Saved rolled orders to {rolled_path}")

    # Write metrics to a summary text file
    summary_path = os.path.join(PROCESSED_DIR, "summary_metrics.txt")
    with open(summary_path, "w") as f:
        f.write("=== E-Commerce Analytics Summary Report ===\n")
        f.write(f"Total Sampled Orders: {len(orders)}\n")
        f.write(f"Total Sampled Users: {orders['user_id'].nunique()}\n")
        f.write(f"Average Basket Size: {orders['basket_size'].mean():.2f}\n")
        f.write(f"Overall Reorder Rate: {reorder_rate:.4f}\n")
        f.write(f"Repeat Customer Share: {orders['is_repeat_customer'].mean():.4f}\n")
        f.write(f"Peak Order Day: {peak_dow}\n")
        f.write(f"Peak Order Hour: {peak_hour}\n")
        f.write(f"Top Department: {top_departments.index[0]}\n")
    print(f"Saved text report to {summary_path}")

if __name__ == "__main__":
    main()
