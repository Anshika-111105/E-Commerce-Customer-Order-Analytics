# Tableau BI Executive Dashboard

This directory contains the configurations and setup guides to compile a production-ready Tableau executive dashboard.

---

## 1. Data Connection & Joins

To compile the analytics workbook in Tableau:
1. **Connect to Text File**: Link `data/processed/integrated_order_items.csv` as the main data source.
2. **Double-click Logical Table**: Add `data/processed/engineered_orders.csv` to the relationship canvas.
3. **Configure Relationship Relationship**:
   * Join Field: `order_id` (from both tables).
   * Cardinality: `Many-to-Many` (or `Many-to-One` depending on table granularity).

---

## 2. Calculated Fields & Metrics

Implement the following calculated formulas in the Tableau Data Pane:

* **Basket Size per Order (Measure)**:
  ```tableau
  // Count items divided by distinct orders
  COUNT([Product Id]) / COUNTD([Order Id])
  ```
* **Overall Reorder Rate (Measure)**:
  ```tableau
  // Percentage of reordered products
  SUM([Reordered]) / COUNT([Product Id])
  ```
* **Repeat Customer Rate (Measure)**:
  ```tableau
  // Percent of users with total order volume > 1
  { FIXED [User Id] : MIN(IF [Total Orders] > 1 THEN 1 ELSE 0 END) }
  ```
* **Day of Week String Label (Dimension)**:
  ```tableau
  // Map index numbers (0-6) to weekdays
  CASE [Order Dow]
    WHEN 0 THEN "Sunday"
    WHEN 1 THEN "Monday"
    WHEN 2 THEN "Tuesday"
    WHEN 3 THEN "Wednesday"
    WHEN 4 THEN "Thursday"
    WHEN 5 THEN "Friday"
    WHEN 6 THEN "Saturday"
  END
  ```
* **Peak Hour Flag (Dimension)**:
  ```tableau
  // Highlight operational surge windows
  IF [Order Hour Of Day] >= 10 AND [Order Hour Of Day] <= 15 THEN "Peak Window"
  ELSE "Normal Window"
  END
  ```

---

## 3. Executive Dashboard Layout

Organize the dashboard sheets on a tiled canvas sized for desktop screens (`1200 x 900` pixels):

### Sheet 1: Sales Trends & Volatility
* **Visual Type**: Line chart showing order counts.
* **Columns**: `Synthetic Days` (continuous dimension).
* **Rows**: `CNTD(Order Id)`.

### Sheet 2: Department and Aisle Treemap
* **Visual Type**: Treemap.
* **Marks**: Size = `COUNT(Product Id)`, Label = `Department` & `Volume Share`.
* **Colors**: Department.

### Sheet 3: Weekly Surge Grid (Heatmap)
* **Visual Type**: Highlight Table.
* **Columns**: `Day of Week String Label` (sorted Sunday to Saturday).
* **Rows**: `Order Hour Of Day` (discrete).
* **Marks (Color)**: `CNTD(Order Id)` using a teal-to-blue gradient.

### Sheet 4: Top Products Table
* **Visual Type**: Rank sorted horizontal bar list.
* **Rows**: `Product Name`.
* **Columns**: `COUNT(Product Id)`.

---

## 4. Slicers and Actions
* **Global Filter**: Drag `Department` and `Customer Segment` to the Filters Shelf and select "Apply to all sheets using this data source".
* **Dashboard Action**: Set "Filter on Click" for Sheet 2 (Department Treemap) so that clicking a department automatically filters the heatmap and top product sheets.
