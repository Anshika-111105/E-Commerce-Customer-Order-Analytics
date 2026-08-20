# Power BI Interactive Dashboards

This directory contains details for building the interactive E-Commerce Analytics Power BI dashboard.

---

## 1. DAX Formulas for Calculated Measures

To ensure dynamic calculations that respond to report page slicers, the following DAX measures are written and added to a `_Measures` table:

* **Total Orders**:
  ```dax
  Total Orders = DISTINCTCOUNT(FactOrders[order_id])
  ```
* **Total Customers**:
  ```dax
  Total Customers = DISTINCTCOUNT(FactOrders[user_id])
  ```
* **Average Basket Size (Items per Order)**:
  ```dax
  Average Basket Size = DIVIDE(COUNT(FactOrderItems[product_id]), [Total Orders], 0)
  ```
* **Overall Reorder Rate**:
  ```dax
  Reorder Rate = DIVIDE(SUM(FactOrderItems[reordered]), COUNT(FactOrderItems[product_id]), 0)
  ```
* **Repeat Customer Purchase Rate**:
  ```dax
  Repeat Customer Rate = 
  VAR CustomerOrders = 
      ADDCOLUMNS(
          VALUES(FactOrders[user_id]),
          "@OrderCount", CALCULATE(COUNT(FactOrders[order_id]))
      )
  VAR RepeatCustomers = 
      FILTER(CustomerOrders, [@OrderCount] > 1)
  RETURN
      DIVIDE(COUNTROWS(RepeatCustomers), COUNTROWS(CustomerOrders), 0)
  ```
* **Month-over-Month Order Growth (MoM %)**:
  ```dax
  MoM Order Growth = 
  VAR CurrentMonthOrders = [Total Orders]
  VAR PriorMonthOrders = CALCULATE([Total Orders], DATEADD(DimDate[Date], -1, MONTH))
  RETURN
      DIVIDE(CurrentMonthOrders - PriorMonthOrders, PriorMonthOrders, 0)
  ```

---

## 2. Dashboard Page Structure

The dashboard contains 4 structured, wowed analytical pages:

### Page 1: Executive Overview
* **Goal**: Provide high-level business performance visibility at a glance.
* **Layout Elements**:
  * **Card Visuals**: `Total Orders`, `Total Customers`, `Average Basket Size`, `Reorder Rate`.
  * **Clustered Column Chart**: Monthly order counts showing trends over time.
  * **Donut Chart**: Volume contribution share by Top Departments (e.g. Produce, Dairy Eggs).
  * **Bar Chart**: Top 10 selling products (featuring bananas, strawberries, avos).

### Page 2: Customer Analytics
* **Goal**: Understand customer lifecycle, frequency, and purchase tiers.
* **Layout Elements**:
  * **KPI Card**: `Repeat Customer Rate`.
  * **Treemap Visual**: Order split by customer segments (`High Value`, `Medium Value`, `Low Value`).
  * **Histogram**: Count of customers grouped by total number of orders placed.
  * **Table Detail**: Top 50 high-value customers with columns: `User ID`, `Order Count`, `Avg Days Between Orders`.

### Page 3: Product Performance
* **Goal**: Analyze demand velocities, brand loyalty, and category success.
* **Layout Elements**:
  * **Matrix Visual**: Sales table grouped by `Department` > `Aisle` showing:
    * `Total Items Sold`
    * `Reorder Rate`
  * **Scatter Plot**: Product popularity (`Order Count` on X-axis) vs Brand Loyalty (`Reorder Rate` on Y-axis).

### Page 4: Time & Order Behavior
* **Goal**: Optimize operations and inventory stocking schedules.
* **Layout Elements**:
  * **Matrix Heatmap**: Days of Week (columns) vs Hours of Day (rows) with conditional background coloring (Yellow-to-Red gradient) showing ordering density.
  * **Column Chart**: Weekend vs Weekday order splits.

---

## 3. Interactive Slicers
Add a collapsible filter panel containing:
1. `Department` (dropdown)
2. `Aisle` (dropdown)
3. `Customer Segment` (buttons)
4. `Date/Time Range` (slicer)
