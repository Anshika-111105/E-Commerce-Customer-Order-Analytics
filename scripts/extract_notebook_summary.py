import pandas as pd
import numpy as np
import os

np.random.seed(42)

# Compute data directory relative to this script
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
def dpath(name):
    return os.path.join(BASE_DIR, name)

# Load and sample orders as in notebook
orders_full = pd.read_csv(dpath("orders.csv"))
SAMPLE_FRAC = 0.075
all_users = orders_full["user_id"].unique()
sampled_users = np.random.choice(all_users, size=int(len(all_users) * SAMPLE_FRAC), replace=False)
orders = orders_full[orders_full["user_id"].isin(sampled_users)].copy()

# Read filtered prior and lookups
order_products_prior = pd.read_csv(dpath("order_products__prior_final.csv"))
products = pd.read_csv(dpath("products.csv"))
aisles = pd.read_csv(dpath("aisles.csv"))
departments = pd.read_csv(dpath("departments.csv"))

# Standardize column names
for df in [orders, order_products_prior, products, aisles, departments]:
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# Baseline mem
baseline_mem = {
    "orders": orders.memory_usage(deep=True).sum() / 1e6,
    "order_products_prior": order_products_prior.memory_usage(deep=True).sum() / 1e6,
    "products": products.memory_usage(deep=True).sum() / 1e6,
}

# optimize_dtypes from notebook
import pandas as _pd

def optimize_dtypes(df):
    df = df.copy()
    for col in df.columns:
        s = df[col]
        try:
            if _pd.api.types.is_object_dtype(s) or _pd.api.types.is_string_dtype(s):
                if s.nunique() / max(len(s), 1) < 0.5:
                    df[col] = s.astype('category')
                continue
            if _pd.api.types.is_bool_dtype(s):
                df[col] = s.astype('uint8')
                continue
            if _pd.api.types.is_integer_dtype(s):
                cmin, cmax = s.min(), s.max()
                if pd.isna(cmin) or pd.isna(cmax):
                    continue
                if cmin >= 0:
                    df[col] = _pd.to_numeric(s, downcast='unsigned')
                else:
                    df[col] = _pd.to_numeric(s, downcast='signed')
                continue
            if _pd.api.types.is_float_dtype(s):
                df[col] = s.astype('float32')
                continue
            if _pd.api.types.is_numeric_dtype(s):
                try:
                    df[col] = _pd.to_numeric(s, downcast='integer')
                except Exception:
                    pass
        except Exception:
            pass
    return df

orders = optimize_dtypes(orders)
order_products_prior = optimize_dtypes(order_products_prior)
products = optimize_dtypes(products)
aisles = optimize_dtypes(aisles)
departments = optimize_dtypes(departments)

memory_report = pd.DataFrame({
    "before_MB": [baseline_mem["orders"], baseline_mem["order_products_prior"], baseline_mem["products"]],
    "after_MB": [
        orders.memory_usage(deep=True).sum() / 1e6,
        order_products_prior.memory_usage(deep=True).sum() / 1e6,
        products.memory_usage(deep=True).sum() / 1e6,
    ],
}, index=["orders", "order_products_prior", "products"])
memory_report["reduction_%"] = (1 - memory_report["after_MB"] / memory_report["before_MB"]) * 100

# Data integration
products_full = (
    products
    .merge(aisles, on="aisle_id", how="left")
    .merge(departments, on="department_id", how="left")
)
order_items = order_products_prior.merge(products_full, on="product_id", how="left")

# Basket size
basket_size = order_items.groupby("order_id").size()

# Merge basket_size into orders (as notebook does)
basket_size_named = basket_size.rename("basket_size")
orders = orders.merge(basket_size_named, on="order_id", how="left")

# Customer order counts and repeat customer flag
customer_order_counts = orders.groupby("user_id").size().rename("total_orders")
orders = orders.merge(customer_order_counts, on="user_id", how="left")
orders["is_repeat_customer"] = (orders["total_orders"] > 1).astype(np.int8)

# summary
reorder_rate = order_products_prior["reordered"].mean()
top_reordered = (
    order_items[order_items["reordered"] == 1]
    .groupby("product_name", observed=True).size()
    .sort_values(ascending=False).head(10)
)

summary = {
    "total_sampled_orders": len(orders),
    "total_sampled_users": orders["user_id"].nunique(),
    "avg_basket_size": round(basket_size.mean(), 2),
    "overall_reorder_rate": round(reorder_rate, 3),
    "repeat_customer_share": round(orders["is_repeat_customer"].mean(), 3),
    "peak_order_dow": int(orders['order_dow'].value_counts().idxmax()),
    "peak_order_hour": int(orders['order_hour_of_day'].value_counts().idxmax()),
    "top_department": None,
}
# compute top_department
top_departments = (
    order_items.groupby("department", observed=True)["order_id"]
    .nunique()
    .sort_values(ascending=False)
)
if len(top_departments) > 0:
    summary['top_department'] = top_departments.index[0]

print('\nMemory report:')
print(memory_report)

print('\nSummary:')
for k,v in summary.items():
    print(f"{k}: {v}")

print('\nTop reordered products:')
print(top_reordered)
