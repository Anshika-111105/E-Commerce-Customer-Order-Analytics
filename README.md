# E-Commerce Customer & Business Intelligence Analytics
### End-to-End Analytics Workflow: SQL | Excel | Power Query | Power BI | Tableau | Python

This repository contains a professional, resume-ready Business Intelligence and Data Analytics solution. It models, cleans, transforms, and analyzes customer purchasing behaviors using the **Instacart Market Basket Analysis** dataset.

The analysis evaluates peak shopping windows, department velocities, basket compositions, and customer loyalty cohorts on a **~750k-row sample** (representing 7.5% of users with full historical order continuity preserved).

---

## Data Pipeline Architecture

The data flows through a modern modular analytics pipeline:

```text
                         ┌──────────────┐
                         │ Raw Dataset  │
                         └──────┬───────┘
                                │
                    ┌───────────▼───────────┐
                    │ Data Cleaning & Prep  │
                    │ Python / Pandas       │
                    └───────────┬───────────┘
                                │
              ┌─────────────────┼─────────────────┐
              │                 │                 │
        ┌─────▼─────┐    ┌──────▼─────┐    ┌──────▼─────┐
        │    SQL    │    │   Excel    │    │Power Query │
        │ Analytics │    │ Analysis   │    │Transform.  │
        └─────┬─────┘    └──────┬─────┘    └──────┬─────┘
              │                 │                 │
              └─────────────────┼─────────────────┘
                                │
                       ┌────────▼────────┐
                       │ BI Data Model   │
                       └────────┬────────┘
                                │
                       ┌────────▼────────┐
                       │                 │
                ┌──────▼──────┐   ┌──────▼──────┐
                │  Power BI   │   │   Tableau   │
                │  Dashboard  │   │  Dashboard  │
                └──────┬──────┘   └──────┬──────┘
                       │                 │
                       └────────┬────────┘
                                ▼
                       Business Insights
                       & Recommendations
```


1. **Extraction & Cleaning (Python)**: Auto-standardizes columns, executes memory optimizations (downcasting data types, categorical mapping), and outputs data partitions.
2. **Database Schema Modeling (SQL)**: Creates MySQL-compatible relational schemas, enforces referential integrity constraints, and aggregates business KPIs.
3. **Excel Advanced Analytics (Excel/Power Query)**: Compiles formatted executive spreadsheets with formulas (`COUNTIFS`, `AVERAGEIFS`, `XLOOKUP`), conditional formatting, and dashboard views.
4. **Data Modeling & Visualization (Power BI / Tableau)**: Builds a clean star-schema relational model and creates interactive executive dashboards.

---

## Technology Stack

* **Database Engine**: MySQL / MariaDB (Compatible SQL queries)
* **Spreadsheet Utilities**: Advanced Excel (Formulas, Pivot Tables, Formatted Dashboard, Power Query transformations)
* **BI Dashboard Engines**: Power BI Desktop | Tableau Desktop
* **Code Base & Pipelines**: Python (Pandas, NumPy, OpenPyXL, Jupyter)

---

## Repository Folder Structure

```
E-Commerce-Customer-Order-Analytics/
│
├── data/
│   ├── raw/                      # Synthetic small CSV samples for pipeline testing
│   └── processed/                # Cleaned, optimized, and integrated CSV outputs
│
├── python/
│   ├── data_cleaning.py          # Column standardizer, duplicate handler, and memory optimizer
│   ├── feature_engineering.py    # Time binning, basket sizing, and customer segmentation
│   └── analysis.py               # Rolling window aggregations and summary metric compiler
│
├── sql/
│   ├── schema.sql                # DDL tables definitions, primary keys, and foreign constraints
│   ├── data_cleaning.sql         # Quality checks, null verifications, and referential checks
│   ├── kpi_analysis.sql          # Primary business KPIs (Averages, reorder shares)
│   ├── customer_analysis.sql     # Customer segmentation, value ranks, and cumulative days
│   ├── product_analysis.sql      # Top products, department aggregates, and volume percentages
│   └── business_questions.sql    # CTE and Window formulations answering the 12 BI questions
│
├── excel/
│   ├── ecommerce_analysis.xlsx   # Stylized workbook with formulas, KPI cards, and dashboards
│   └── README.md                 # Excel formulas guide and worksheet index
│
├── power_query/
│   └── transformations.md        # Power Query transformation steps and M-Code pipeline
│
├── powerbi/
│   ├── README.md                 # DAX calculated measures and Page layouts
│   └── data_model.md             # Star Schema design and active relationships map
│
├── tableau/
│   └── README.md                 # Tableau connection instructions, calculated fields, and views
│
├── notebooks/
│   ├── 01_pandas_mastery.ipynb   # Raw Python EDA notebook
│   └── 01_pandas_mastery_executed.ipynb # Executed notebook containing outputs and charts
│
├── outputs/
│   └── charts/                   # Output visualization png charts
│       ├── dow_hour_heatmap.png  # DOW vs hour order density heatmap
│       └── rolling_order_volume.png # Rolling 7-day average orders count
│
├── insights.md                   # Structured Findings-Evidence-Impact-Recommendations report
├── requirements.txt              # Project dependency installations
└── README.md                     # Main project directory overview
```

---

## Headline Business KPIs

The analytical results compiled from the sample dataset are summarized below:

| Metric | Calculated Value | Formula Source |
|---|---|---|
| **Total Sampled Orders** | 257,472 | `DISTINCTCOUNT(FactOrders[order_id])` |
| **Total Sampled Customers** | 15,465 | `DISTINCTCOUNT(FactOrders[user_id])` |
| **Average Basket Size** | 10.14 items | `COUNT(FactOrderItems[product_id]) / DISTINCTCOUNT(FactOrders[order_id])` |
| **Overall Reorder Rate** | 59.0% | `SUM(FactOrderItems[reordered]) / COUNT(FactOrderItems[product_id])` |
| **Repeat Customer Rate** | 100.0% | Segment of users with total history > 1 order |
| **Peak Shopping Hour** | 10:00 AM | Max orders count by Hour slice |
| **Peak Shopping Day** | Sunday | Max orders count by DOW slice |
| **Top Department** | Produce | 181,727 unique orders |

---

## Visual Analytics Gallery

To provide instant visibility for stakeholders and recruiters, the project includes these 6 core charts generated from the pipeline:

### 1. Daily Activity Surge Heatmap
Tracks transaction volumes across weekdays and hours to identify operational surge peaks.
![Day of Week vs Hour Heatmap](outputs/charts/dow_hour_heatmap.png)

### 2. Rolling Order Volume & Trends
Smoothes daily order volumes using a 7-day rolling window to show customer purchase frequencies.
![7-Day Rolling Order Average](outputs/charts/rolling_order_volume.png)

### 3. Top 10 Most Ordered Products
Highlights product velocity and staple demand.
![Top 10 Products](outputs/charts/top_products.png)

### 4. Order Volume & Reorder Rates by Department
Summarizes item counts per category and indicates which department drives the highest repeat loyalty.

| Department Volume | Department Reorder Rate |
|---|---|
| ![Department Volume](outputs/charts/department_volume.png) | ![Department Reorder Rate](outputs/charts/department_reorder_rate.png) |

### 5. Basket Size Distribution
Displays checkout item counts per order.
![Basket Size Distribution](outputs/charts/basket_size_distribution.png)

---

## SQL Analytics Examples

SQL analytics queries are modularized under `sql/` to verify performance metrics. Here is an example query from [`sql/business_questions.sql`](file:///c:/Users/hp/OneDrive/Desktop/Code/InstaMart%20Customer%20Analytics/sql/business_questions.sql):

```sql
-- Segmenting customers based on purchase volume and average basket sizes
WITH customer_orders AS (
    SELECT 
        o.user_id, 
        COUNT(DISTINCT o.order_id) as total_orders,
        AVG(basket_sizes.basket_size) as avg_basket_size
    FROM orders o
    JOIN (
        SELECT order_id, COUNT(*) as basket_size 
        FROM order_products 
        GROUP BY order_id
    ) basket_sizes ON o.order_id = basket_sizes.order_id
    GROUP BY o.user_id
)
SELECT 
    user_id,
    total_orders,
    avg_basket_size,
    CASE 
        WHEN total_orders >= 10 AND avg_basket_size >= 12 THEN 'High Volume, Large Basket (VIP)'
        WHEN total_orders >= 10 AND avg_basket_size < 12 THEN 'High Volume, Small Basket (Frequent)'
        WHEN total_orders < 10 AND avg_basket_size >= 12 THEN 'Low Volume, Large Basket (Stock-up)'
        ELSE 'Low Volume, Small Basket (Occasional)'
    END as user_segment
FROM customer_orders
ORDER BY total_orders DESC;
```

---

## Power Query & BI Modeling

* **Power Query Pipeline**: Transforms source files, maps day index keys using M expressions, cleans empty first-order intervals, and auto-filters orphans.
* **Star Schema Relationship Map**:
  * Central fact table `FactOrders` relates `Many-to-One` with `DimCustomer` (`user_id`).
  * Fact table `FactOrderItems` relates `Many-to-One` with `DimProduct` (`product_id`) and `FactOrders` (`order_id`).
* **Visual Layout Pages**:
  * **Page 1: Executive Overview**: High-level KPIs, monthly ordering trends, top products bar chart, and department volume shares.
  * **Page 2: Customer Segments**: Segment maps by transaction counts and VIP retention metrics.
  * **Page 3: Product Performance**: Product loyalty scatter plots and category metrics matrix.
  * **Page 4: Time Analysis**: Grid heatmaps displaying order activity by hour of day and day of week.

---

## Advanced Excel Analytics

The workbook [`excel/ecommerce_analysis.xlsx`](file:///c:/Users/hp/OneDrive/Desktop/Code/InstaMart%20Customer%20Analytics/excel/ecommerce_analysis.xlsx) displays the data modeling and calculation functions:
* **Dynamic Calculations**: Counts records, averages times, and runs criteria counts using `COUNTA`, `SUMIFS`, `COUNTIFS`, `AVERAGEIFS`, and `XLOOKUP`.
* **Dashboard Interface**: Styled in executive Dark Navy, featuring large visual KPI blocks, Top 5 department summaries, and weekday activity summaries.

---

## Key Business Insights & Recommendations

* **Produce Stocking Shifts**: Produce makes up the majority of transaction volumes (181,727 unique orders), led by bananas and strawberries. Supply chain managers must ensure stock levels are secure ahead of the 10:00 AM daily shopping rush.
* **Logistic Capacity Slices**: Logistic loads peak between 10:00 AM and 3:00 PM. Businesses should optimize picking shifts and offer off-peak pricing discounts to distribute the demand load.
* **Checklist Reordering**: High reorder rates (59.0%) indicate that groceries are purchased as a routine utility. Suggesting items dynamically from the customer's top 10 reordered items during checkout will minimize order friction.

For a detailed evaluation of findings, evidence, business impacts, and actionable recommendations, see [`insights.md`](insights.md).

---

## Skills Demonstrated

* **Data Engineering & ETL**: Modularized Python pipelines, openpyxl workbook generators, and Power Query M-code modeling.
* **Advanced SQL Querying**: Relational modeling, DDL schema validation, CTEs, Window functions, and multi-key joins.
* **Advanced Excel Modeling**: Conditional math formulas (`COUNTIFS`, `AVERAGEIFS`), text builders, structural mapping, and executive dashboard design.
* **BI Dashboard Architecture**: Star Schema model layouts, DAX calculated measures, Tableau calculated fields, and interactive chart designs.
* **Business Analytics & Strategy**: Transforming metrics into actionable logistics and stock optimization recommendations.

---

## How to Run

### 1. Initialize Pipeline & Clean Data
```bash
# Clone the repository
git clone https://github.com/Anshika-111105/E-Commerce-Customer-Order-Analytics.git
cd E-Commerce-Customer-Order-Analytics

# Setup Python Virtual Environment
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate # macOS/Linux

# Install requirements
pip install -r requirements.txt

# Run the synthetic data generator (sets up mock files for local run)
python scripts/generate_sample_raw.py

# Execute the pipeline
python python/data_cleaning.py
python python/feature_engineering.py
python python/analysis.py
```

### 2. Generate Excel Workbook
```bash
# Generates the stylized Excel dashboard file
python scripts/generate_excel.py
```
Open [`excel/ecommerce_analysis.xlsx`](file:///c:/Users/hp/OneDrive/Desktop/Code/InstaMart%20Customer%20Analytics/excel/ecommerce_analysis.xlsx) to inspect the sheets.

### 3. Database SQL Queries
Import the files in [`sql/`](file:///c:/Users/hp/OneDrive/Desktop/Code/InstaMart%20Customer%20Analytics/sql) into your SQL engine (MySQL / MariaDB) to query the datasets.

### 4. BI Dashboards
Open Power BI Desktop or Tableau Desktop and load the datasets from `data/processed/` using the instructions provided in [`powerbi/`](file:///c:/Users/hp/OneDrive/Desktop/Code/InstaMart%20Customer%20Analytics/powerbi) and [`tableau/`](file:///c:/Users/hp/OneDrive/Desktop/Code/InstaMart%20Customer%20Analytics/tableau).

---

## Resume Alignment

**E-Commerce Customer & Business Intelligence Analytics**  
*SQL | Excel | Power Query | Power BI | Tableau | Python*  
* Developed an end-to-end customer order analytics solution analyzing ~750k shopping records, mapping consumer purchasing behavior to derive actionable supply chain optimizations.
* Designed modular Python pipelines to standardize and clean files, reducing dataframe memory footprints by up to 79.7% through numeric downcasting and categorical mapping.
* Engineered a wowed multi-sheet Excel dashboard and database analytics layers using MySQL schemas, aggregating metrics across 12 business questions via CTEs, joins, and window functions.
* Architected a Power BI/Tableau star-schema model (FactOrders, DimCustomer, DimProduct) and calculated DAX measures, detailing logistics and restocking curves that peak during mid-day windows.