import os
import pandas as pd
import numpy as np

def optimize_dtypes(df):
    """
    Optimizes memory usage of pandas dataframes by downcasting numeric columns
    and converting low-cardinality object/string columns to category.
    """
    df = df.copy()
    for col in df.columns:
        s = df[col]
        try:
            # Object / string: convert to category when cardinality is low
            if pd.api.types.is_object_dtype(s) or pd.api.types.is_string_dtype(s):
                if s.nunique() / max(len(s), 1) < 0.5:
                    df[col] = s.astype('category')
                continue
            # Booleans -> uint8
            if pd.api.types.is_bool_dtype(s):
                df[col] = s.astype('uint8')
                continue
            # Integers: downcast to smallest possible signed/unsigned integer
            if pd.api.types.is_integer_dtype(s):
                cmin, cmax = s.min(), s.max()
                if pd.isna(cmin) or pd.isna(cmax):
                    continue
                if cmin >= 0:
                    df[col] = pd.to_numeric(s, downcast='unsigned')
                else:
                    df[col] = pd.to_numeric(s, downcast='signed')
                continue
            # Floats: downcast to float32
            if pd.api.types.is_float_dtype(s):
                df[col] = s.astype('float32')
                continue
        except Exception:
            pass
    return df

def main():
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
    PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
    os.makedirs(PROCESSED_DIR, exist_ok=True)

    print("--- Phase 1: Loading Raw Data ---")
    files = {
        "orders": "orders.csv",
        "order_products": "order_products__prior.csv",
        "products": "products.csv",
        "aisles": "aisles.csv",
        "departments": "departments.csv"
    }

    dfs = {}
    for name, filename in files.items():
        filepath = os.path.join(RAW_DIR, filename)
        if not os.path.exists(filepath):
            # Fallback to base data folder
            filepath = os.path.join(BASE_DIR, "data", filename)
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"Missing input file: {filename}")
        
        dfs[name] = pd.read_csv(filepath)
        print(f"Loaded {name}: {dfs[name].shape}")

    print("\n--- Phase 2: Data Cleaning & Column Standardization ---")
    for name, df in dfs.items():
        # Standardize column names
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
        
        # Drop duplicate rows
        before_rows = len(df)
        df.drop_duplicates(inplace=True)
        after_rows = len(df)
        if before_rows != after_rows:
            print(f"Dropped {before_rows - after_rows} duplicates from {name}")

        # Check for missing values
        null_counts = df.isnull().sum()
        if null_counts.sum() > 0:
            print(f"Missing values in {name}:")
            print(null_counts[null_counts > 0])
        else:
            print(f"No missing values in {name}")

    print("\n--- Phase 3: Memory Optimization ---")
    optimized_dfs = {}
    for name, df in dfs.items():
        before_mem = df.memory_usage(deep=True).sum() / 1e6
        opt_df = optimize_dtypes(df)
        after_mem = opt_df.memory_usage(deep=True).sum() / 1e6
        reduction = (1 - after_mem / before_mem) * 100
        print(f"{name} Memory: {before_mem:.3f}MB -> {after_mem:.3f}MB ({reduction:.1f}% reduction)")
        optimized_dfs[name] = opt_df

    print("\n--- Phase 4: Saving Processed Data ---")
    for name, df in optimized_dfs.items():
        out_path = os.path.join(PROCESSED_DIR, f"cleaned_{name}.csv")
        df.to_csv(out_path, index=False)
        print(f"Saved {name} to {out_path}")

if __name__ == "__main__":
    main()
