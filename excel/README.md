# Advanced Excel Business Analysis Layer

This directory contains the business analysis workbook [`ecommerce_analysis.xlsx`](ecommerce_analysis.xlsx). The workbook is fully structured, stylized, and contains dynamic Excel formulas demonstrating advanced data manipulation, aggregation, and visualization capabilities.

---

## Workbook Structure & Organization

The workbook is organized into 8 distinct sheets to provide a clean separation between raw data, analytical models, and visual presentations:

1. **`Raw_Data`**: Imported order details containing raw columns (`order_id`, `user_id`, `order_number`, `order_dow`, `order_hour_of_day`, `days_since_prior_order`, `product_name`, `department`, `reordered`).
2. **`Cleaned_Data`**: Formatted data executing parsing steps (e.g. mapping day numbers to names, replacing blank first-order intervals with `0`).
3. **`KPI_Summary`**: The analytical core computing high-level retail metrics using Excel formulas.
4. **`Pivot_Analysis`**: Tabular calculations summarizing sales volume and reorder metrics by product departments.
5. **`Customer_Analysis`**: Order count frequencies, repeat indicators, and value segmentation tiers at the user level.
6. **`Product_Analysis`**: Order velocities and brand-loyalty metrics for top products.
7. **`Time_Analysis`**: Sales distribution arrays grouped by Day of the Week (DOW) and Hour of the Day.
8. **`Executive_Dashboard`**: A wowed visual page styled in Dark Navy (`#1F497D`) containing KPI cards, tables, and instructional widgets.

---

## Excel Formulas Utilized

The following Excel formulas are embedded dynamically inside the sheet cells:

* **Text Formatting & Lookup**:
  * Mapping day-of-week indexes (0-6) to strings:
    ```excel
    =CHOOSE(Raw_Data!H2+1, "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
    ```
* **Handling Empty and Null Values**:
  * Cleaning empty first-order intervals:
    ```excel
    =IFERROR(Raw_Data!J2, 0)
    ```
* **Summary & Count Metrics**:
  * Calculating records dynamically:
    ```excel
    =COUNTA(Raw_Data!A2:A201)
    ```
  * Average days between orders:
    ```excel
    =AVERAGE(Cleaned_Data!F2:F101)
    ```
* **Conditional Aggregations**:
  * Aggregating volume by department:
    ```excel
    =COUNTIFS(Cleaned_Data!$H$2:$H$101, "produce")
    ```
  * Aggregating reorder rates by department:
    ```excel
    =AVERAGEIFS(Cleaned_Data!$I$2:$I$101, Cleaned_Data!$H$2:$H$101, "produce")
    ```
* **Multi-Conditional Logic & Binning**:
  * Segmenting customers by volume:
    ```excel
    =IF(C5>25, "High Value", IF(C5>10, "Medium Value", "Low Value"))
    ```

---

## Design Choices & Theme

* **Color Palette**: Classic executive navy (`#1F497D` header fills with white bold text).
* **Gridlines**: Kept visible (`showGridLines = True`) to maintain tabular readability.
* **KPI Cards**: Merged cells with light gray fills (`#F2F2F2`), thin borders (`#D9D9D9`), and large bold numbers (`20pt`) to highlight critical performance indicators instantly.
* **Auto-Fit Widths**: Row/column cells auto-calculate content widths and apply padding to prevent text truncation (`###` errors).
