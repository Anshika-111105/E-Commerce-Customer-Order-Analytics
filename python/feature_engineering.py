import os
import pandas as pd
import numpy as np

def main():
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

    orders_path = os.path.join(PROCESSED_DIR, "cleaned_orders.csv")
    items_path = os.path.join(PROCESSED_DIR, "cleaned_order_products.csv")

    if not os.path.exists(orders_path) or not os.path.exists(items_path):
        raise FileNotFoundError("Cleaned files from Phase 1 missing. Please run data_cleaning.py first.")

    orders = pd.read_csv(orders_path)
    items = pd.read_csv(items_path)

    print("--- Phase 5: Feature Engineering - Time & Basket Composition ---")

    # Time-based features
    # Standard Instacart encoding has 0 (Sunday) and 1 (Monday) as peak weekend days
    WEEKEND_DAYS = [0, 1]
    orders["is_weekend"] = orders["order_dow"].isin(WEEKEND_DAYS).astype(np.uint8)
    orders["is_morning"] = orders["order_hour_of_day"].between(6, 11).astype(np.uint8)
    orders["is_night"] = orders["order_hour_of_day"].between(21, 23).astype(np.uint8)

    # Basket composition features
    basket_size = items.groupby("order_id").size().rename("basket_size")
    orders = orders.merge(basket_size, on="order_id", how="left")
    
    # Fill NaN basket sizes (if any orders had no items listed) with 0
    orders["basket_size"] = orders["basket_size"].fillna(0).astype(np.uint16)

    # Basket size bins
    orders["basket_category"] = pd.cut(
        orders["basket_size"], 
        bins=[-1, 5, 15, np.inf],
        labels=["Small Basket", "Medium Basket", "Large Basket"]
    )
    print("Basket size category counts:")
    print(orders["basket_category"].value_counts())

    print("\n--- Phase 6: Feature Engineering - Customer Value Segmentation ---")

    # Customer value based on total order history volume
    customer_order_counts = orders.groupby("user_id").size().rename("total_orders")
    orders = orders.merge(customer_order_counts, on="user_id", how="left")
    
    # Value tier segmentation (using qcut to create balanced bins)
    try:
        orders["customer_value"] = pd.qcut(
            orders["total_orders"], 
            q=3, 
            labels=["Low Value", "Medium Value", "High Value"], 
            duplicates="drop"
        )
    except ValueError:
        # Fallback if sample dataset is too small/uniform for qcut
        orders["customer_value"] = pd.cut(
            orders["total_orders"],
            bins=[0, 3, 7, np.inf],
            labels=["Low Value", "Medium Value", "High Value"]
        )

    print("Customer value tier counts:")
    print(orders["customer_value"].value_counts())

    # Repeat customer flag (more than 1 order)
    orders["is_repeat_customer"] = (orders["total_orders"] > 1).astype(np.uint8)
    repeat_prop = orders["is_repeat_customer"].mean()
    print(f"Repeat customer share: {repeat_prop:.1%}")

    # Save output
    out_path = os.path.join(PROCESSED_DIR, "engineered_orders.csv")
    orders.to_csv(out_path, index=False)
    print(f"\nSaved engineered orders data to {out_path}")

if __name__ == "__main__":
    main()
