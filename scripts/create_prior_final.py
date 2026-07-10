import pandas as pd
import os

# Compute data directory relative to this script file so script works
# regardless of current working directory when invoked
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
SAMPLED = os.path.join(BASE_DIR, "sampled_order_ids.txt")
IN = os.path.join(BASE_DIR, "order_products__prior.csv")
OUT = os.path.join(BASE_DIR, "order_products__prior_final.csv")
CHUNKSIZE = 200000

if not os.path.exists(SAMPLED):
    raise SystemExit(f"Sampled order ids file not found: {SAMPLED}")
if not os.path.exists(IN):
    raise SystemExit(f"Input file not found: {IN}")

with open(SAMPLED, "r") as f:
    sampled_ids = set(int(line.strip()) for line in f if line.strip())

print(f"Loaded {len(sampled_ids)} sampled order ids")

first = True
rows_written = 0
for i, chunk in enumerate(pd.read_csv(IN, chunksize=CHUNKSIZE)):
    filtered = chunk[chunk["order_id"].isin(sampled_ids)]
    if not filtered.empty:
        filtered.to_csv(OUT, mode="a", index=False, header=first)
        first = False
        rows_written += len(filtered)
    print(f"Chunk {i+1}: kept {len(filtered)} rows")

if os.path.exists(OUT):
    print(f"Finished. Wrote {rows_written} rows to {OUT} ({os.path.getsize(OUT)} bytes)")
else:
    print("No rows matched; no output file written")
