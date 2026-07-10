# Key Insights

> Analysis uses a ~750k-row user-level sample (sampled users = 7.5% of the population). All figures below are computed on this sample.

**Headline Metrics**
- **Total sampled orders:** 257,472
- **Total sampled users:** 15,465
- **Average basket size:** 10.14 items
- **Overall reorder rate:** 0.590
- **Repeat-customer share:** 1.000 (computed on sampled orders)
- **Peak order day-of-week (encoded):** 0 — verify source encoding before labeling weekday/weekend
- **Peak order hour:** 10:00
- **Top department by unique orders:** produce

**Top 10 Reordered Products (by reorder count)**
- Banana — 29,116
- Bag of Organic Bananas — 24,269
- Organic Strawberries — 15,999
- Organic Baby Spinach — 14,162
- Organic Hass Avocado — 13,308
- Organic Avocado — 10,378
- Organic Whole Milk — 9,126
- Organic Raspberries — 8,081
- Large Lemon — 7,963
- Limes — 7,486

**Memory / Performance Notes**
- `orders`: reduced from ~30.38 MB → ~6.18 MB (≈79.7% reduction) after dtype optimization
- `order_products_prior`: reduced from ~78.51 MB → ~19.63 MB (≈75.0% reduction)
- `products`: reduced from ~5.57 MB → ~4.59 MB (≈17.6% reduction)

**Business Recommendations**
- Inventory: prioritize replenishment for top reordered SKUs (bananas, strawberries, avocados) and the `produce` department ahead of peak hour windows.
- Promotions: test targeted offers around off-peak hours to smooth demand; focus loyalty offers to customers in the high-value tier.
- Merchandising: increase visibility of frequently re-ordered organic items (e.g., organic bananas, berries) — strong repeat demand suggests subscription / bundle opportunities.
- Engineering: keep the `order_products__prior_final.csv` pre-filter in `data/` for faster notebook runs; dtype downcasting yields large memory savings and should be applied before heavy merges.

If you'd like, I can: (1) convert `order_dow` encoding to weekday names and update the peak-day text, (2) add small charts to `charts/`, or (3) open the executed notebook for review.