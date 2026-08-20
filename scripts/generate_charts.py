import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def main():
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
    CHARTS_DIR = os.path.join(BASE_DIR, "outputs", "charts")
    
    os.makedirs(CHARTS_DIR, exist_ok=True)

    orders_path = os.path.join(PROCESSED_DIR, "engineered_orders.csv")
    rolled_path = os.path.join(PROCESSED_DIR, "rolled_orders.csv")
    items_path = os.path.join(PROCESSED_DIR, "integrated_order_items.csv")

    if not all(os.path.exists(p) for p in [orders_path, rolled_path, items_path]):
        raise FileNotFoundError("Cleaned files missing. Please run data pipeline first.")

    orders = pd.read_csv(orders_path)
    rolled_orders = pd.read_csv(rolled_path)
    order_items = pd.read_csv(items_path)

    # Set styling
    sns.set_theme(style="whitegrid")
    plt.rcParams["font.family"] = "Segoe UI"
    plt.rcParams["axes.edgecolor"] = "#CCCCCC"
    plt.rcParams["axes.linewidth"] = 0.8

    # 1. Day of Week vs Hour Heatmap
    print("Generating Heatmap...")
    dow_hour_pivot = orders.pivot_table(
        index="order_dow", columns="order_hour_of_day",
        values="order_id", aggfunc="count"
    ).fillna(0)
    
    plt.figure(figsize=(12, 6))
    sns.heatmap(dow_hour_pivot, cmap="YlOrRd", annot=False, cbar_kws={'label': 'Order Count'})
    plt.title("Order Volume Heatmap by Day of Week and Hour", fontsize=14, pad=15, fontweight="bold", color="#1F497D")
    plt.xlabel("Hour of Day", fontsize=11)
    plt.ylabel("Day of Week (0 = Sunday)", fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "dow_hour_heatmap.png"), dpi=150, bbox_inches="tight")
    plt.close()

    # 2. Rolling Order Volume Over Time
    print("Generating Rolling Order Volume Chart...")
    daily_orders = rolled_orders.groupby("cum_days").size().rename("order_count").sort_index()
    rolling_avg = daily_orders.rolling(window=7, min_periods=1).mean()

    plt.figure(figsize=(12, 5))
    plt.plot(daily_orders.index, daily_orders.values, alpha=0.3, label="Daily order count", color="#1F497D")
    plt.plot(rolling_avg.index, rolling_avg.values, color="crimson", linewidth=2.5, label="7-day rolling avg")
    plt.xlabel("Cumulative Days (Synthetic Axis)", fontsize=11)
    plt.ylabel("Order Count", fontsize=11)
    plt.title("Daily Order Volume & 7-Day Rolling Average", fontsize=14, pad=15, fontweight="bold", color="#1F497D")
    plt.legend(frameon=True, facecolor="white", edgecolor="none")
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "rolling_order_volume.png"), dpi=150, bbox_inches="tight")
    plt.close()

    # 3. Top 10 Selling Products
    print("Generating Top Products Chart...")
    top_products = order_items["product_name"].value_counts().head(10).sort_values(ascending=True)
    
    plt.figure(figsize=(10, 6))
    colors = sns.color_palette("Blues_d", n_colors=10)
    top_products.plot(kind="barh", color=colors)
    plt.title("Top 10 Most Ordered Products", fontsize=14, pad=15, fontweight="bold", color="#1F497D")
    plt.xlabel("Order Count", fontsize=11)
    plt.ylabel("Product Name", fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "top_products.png"), dpi=150, bbox_inches="tight")
    plt.close()

    # 4. Order Volume by Department
    print("Generating Department Volume Chart...")
    dept_vol = order_items["department"].value_counts().head(10)
    
    plt.figure(figsize=(10, 6))
    sns.barplot(x=dept_vol.values, y=dept_vol.index, palette="viridis", hue=dept_vol.index, legend=False)
    plt.title("Order Volume by Department (Top 10)", fontsize=14, pad=15, fontweight="bold", color="#1F497D")
    plt.xlabel("Total Items Ordered", fontsize=11)
    plt.ylabel("Department", fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "department_volume.png"), dpi=150, bbox_inches="tight")
    plt.close()

    # 5. Reorder Rate by Department
    print("Generating Department Reorder Rate Chart...")
    dept_reorder = order_items.groupby("department")["reordered"].mean().sort_values(ascending=False).head(10)
    
    plt.figure(figsize=(10, 6))
    sns.barplot(x=dept_reorder.values, y=dept_reorder.index, palette="flare", hue=dept_reorder.index, legend=False)
    plt.title("Reorder Rate by Department (Top 10)", fontsize=14, pad=15, fontweight="bold", color="#1F497D")
    plt.xlabel("Reorder Rate (%)", fontsize=11)
    plt.ylabel("Department", fontsize=11)
    plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x*100:.0f}%'))
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "department_reorder_rate.png"), dpi=150, bbox_inches="tight")
    plt.close()

    # 6. Basket Size Distribution
    print("Generating Basket Size Distribution Chart...")
    plt.figure(figsize=(10, 6))
    sns.histplot(orders["basket_size"], bins=15, kde=True, color="#1F497D", edgecolor="white")
    plt.title("Distribution of Basket Sizes per Order", fontsize=14, pad=15, fontweight="bold", color="#1F497D")
    plt.xlabel("Items per Basket", fontsize=11)
    plt.ylabel("Number of Orders", fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "basket_size_distribution.png"), dpi=150, bbox_inches="tight")
    plt.close()

    print("Successfully generated all 6 project charts!")

if __name__ == "__main__":
    main()
