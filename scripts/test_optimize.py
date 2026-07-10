import pandas as pd
import numpy as np

# Reuse the same logic as the notebook's optimized function for testing

def optimize_dtypes(df):
    import pandas as _pd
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

# Small test dataframe with various types
pdf = pd.DataFrame({
    'a_int': np.array([1,2,3,4], dtype=np.int64),
    'b_uint_like': np.array([0,1,2,3], dtype=np.int64),
    'c_neg': np.array([-100, 0, 50, 127], dtype=np.int64),
    'd_float': np.array([1.0, 2.5, np.nan, 4.0], dtype=np.float64),
    'e_obj': ['x','y','x','z'],
    'f_bool': [True, False, True, False]
})

print('Before dtypes:')
print(pdf.dtypes)

opt = optimize_dtypes(pdf)
print('\nAfter dtypes:')
print(opt.dtypes)
print('\nMemory before (MB):', pdf.memory_usage(deep=True).sum()/1e6)
print('Memory after  (MB):', opt.memory_usage(deep=True).sum()/1e6)
