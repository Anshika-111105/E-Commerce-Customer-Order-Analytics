import os
import pandas as pd
import numpy as np

# Set directories
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
DATA_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(RAW_DIR, exist_ok=True)

# 1. Generate Departments
depts_data = {
    "department_id": [1, 2, 3, 4, 7, 12, 13, 16, 19],
    "department": ["frozen", "other", "bakery", "produce", "beverages", "meat seafood", "pantry", "dairy eggs", "snacks"]
}
depts_df = pd.DataFrame(depts_data)
depts_df.to_csv(os.path.join(RAW_DIR, "departments.csv"), index=False)
depts_df.to_csv(os.path.join(DATA_DIR, "departments.csv"), index=False)

# 2. Generate Aisles
aisles_data = {
    "aisle_id": [24, 35, 36, 61, 84, 94, 104, 108, 115],
    "aisle": ["fresh fruits", "poultry counter", "butter", "cookies cakes", "milk", "tea", "spices seasonings", "other creams cheeses", "water seltzer sparkling water"]
}
aisles_df = pd.DataFrame(aisles_data)
aisles_df.to_csv(os.path.join(RAW_DIR, "aisles.csv"), index=False)
aisles_df.to_csv(os.path.join(DATA_DIR, "aisles.csv"), index=False)

# 3. Generate Products
products_data = {
    "product_id": [1, 2, 3, 4, 5, 24852, 13176, 21137, 21903, 47209, 47766, 27845, 27960, 47626],
    "product_name": [
        "Chocolate Sandwich Cookies", "All-Seasons Salt", "Robust Golden Unsweetened Oolong Tea",
        "Smart Ones Classic Favorites Mini Rigatoni", "Green Chile Anytime Sauce",
        "Banana", "Bag of Organic Bananas", "Organic Strawberries", "Organic Baby Spinach",
        "Organic Hass Avocado", "Organic Avocado", "Organic Whole Milk", "Organic Raspberries", "Large Lemon"
    ],
    "aisle_id": [61, 104, 94, 61, 104, 24, 24, 24, 24, 24, 24, 84, 24, 24],
    "department_id": [19, 13, 7, 19, 13, 4, 4, 4, 4, 4, 4, 16, 4, 4]
}
products_df = pd.DataFrame(products_data)
products_df.to_csv(os.path.join(RAW_DIR, "products.csv"), index=False)
products_df.to_csv(os.path.join(DATA_DIR, "products.csv"), index=False)

# 4. Generate Orders (Synthetic 50 orders across 5 users)
np.random.seed(42)
users = [101, 102, 103, 104, 105]
orders_list = []
order_id_counter = 1000

for u in users:
    num_orders = np.random.randint(4, 11)
    for o_num in range(1, num_orders + 1):
        order_id = order_id_counter
        order_id_counter += 1
        order_dow = np.random.randint(0, 7)
        order_hour = np.random.randint(8, 21)
        days_since = np.nan if o_num == 1 else float(np.random.randint(1, 31))
        orders_list.append({
            "order_id": order_id,
            "user_id": u,
            "eval_set": "prior",
            "order_number": o_num,
            "order_dow": order_dow,
            "order_hour_of_day": order_hour,
            "days_since_prior_order": days_since
        })

orders_df = pd.DataFrame(orders_list)
orders_df.to_csv(os.path.join(RAW_DIR, "orders.csv"), index=False)
orders_df.to_csv(os.path.join(DATA_DIR, "orders.csv"), index=False)

# Save order IDs for sampling pre-filter reference
orders_df["order_id"].astype(str).to_csv(os.path.join(DATA_DIR, "sampled_order_ids.txt"), index=False, header=False)

# 5. Generate Order Products (Details for the orders)
order_details = []
product_ids = products_df["product_id"].tolist()

for _, row in orders_df.iterrows():
    order_id = row["order_id"]
    # Pick a basket size between 3 and 15 items
    basket_size = np.random.randint(3, 16)
    chosen_products = np.random.choice(product_ids, size=min(basket_size, len(product_ids)), replace=False)
    for idx, p_id in enumerate(chosen_products):
        reordered = int(np.random.rand() > 0.4) # 60% reorder rate
        order_details.append({
            "order_id": order_id,
            "product_id": p_id,
            "add_to_cart_order": idx + 1,
            "reordered": reordered
        })

order_details_df = pd.DataFrame(order_details)
order_details_df.to_csv(os.path.join(RAW_DIR, "order_products__prior.csv"), index=False)
order_details_df.to_csv(os.path.join(DATA_DIR, "order_products__prior_final.csv"), index=False)

print("Generated synthetic raw and sampled datasets under data/raw/ and data/")
