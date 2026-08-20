# Power Query Transformation Pipeline

This document details the step-by-step ETL (Extract, Transform, Load) pipeline implemented using Power Query in Excel / Power BI.

---

## Data Pipeline Sequence

The pipeline imports raw tables and builds two primary star-schema components: a **Fact Table** (`FactOrders`) and **Dimension Tables** (`DimCustomer`, `DimProduct`, `DimDate`).

```mermaid
graph TD
    RawOrders[orders.csv] --> PQ_Orders[Power Query Orders]
    RawItems[order_products__prior.csv] --> PQ_Items[Power Query Items]
    RawProducts[products.csv] --> PQ_Products[Power Query Products]
    RawAisles[aisles.csv] --> PQ_Aisles[Power Query Aisles]
    RawDepts[departments.csv] --> PQ_Depts[Power Query Departments]
    
    PQ_Products & PQ_Aisles & PQ_Depts --> MergeProducts[Merge DimProduct]
    PQ_Orders & PQ_Items --> MergeOrders[Merge FactOrders]
```

---

## 1. Dimensional Tables Prep

### DimProduct (Merge of Products, Aisles, and Departments)
1. **Source**: Import `products.csv`.
2. **Merge Queries**: Merge `aisles` on `aisle_id` and `departments` on `department_id`.
3. **Expand Columns**: Select only `aisle` and `department` fields, discarding their respective ID keys.
4. **Data Types**: Set `product_id`, `aisle_id`, and `department_id` to **Integer**; `product_name`, `aisle`, and `department` to **Text**.

**M-Code Snippet:**
```powerquery
let
    Source = Csv.Document(File.Contents("C:\Data\products.csv"),[Delimiter=",", Columns=4, Encoding=1252, QuoteStyle=QuoteStyle.None]),
    PromoteHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangeTypes = Table.TransformColumnTypes(PromoteHeaders,{{"product_id", Int64.Type}, {"product_name", type text}, {"aisle_id", Int64.Type}, {"department_id", Int64.Type}}),
    MergeAisles = Table.NestedJoin(ChangeTypes, {"aisle_id"}, aisles, {"aisle_id"}, "aisles", JoinKind.LeftOuter),
    ExpandAisles = Table.ExpandTableColumn(MergeAisles, "aisles", {"aisle"}, {"aisle"}),
    MergeDepts = Table.NestedJoin(ExpandAisles, {"department_id"}, departments, {"department_id"}, "departments", JoinKind.LeftOuter),
    ExpandDepts = Table.ExpandTableColumn(MergeDepts, "departments", {"department"}, {"department"})
in
    ExpandDepts
```

---

## 2. Fact Table Prep

### FactOrders (Combined Orders & Order Items)
1. **Source**: Import `orders.csv` and `order_products__prior_final.csv`.
2. **Standardize Column Names**: Ensure lowercase snake_case standard (`order_id`, `user_id`, `order_dow`, etc.).
3. **Handle Missing Values**:
   * Nulls in `days_since_prior_order` represent the customer's first-ever order.
   * *Transformation*: Replace `null` with `0` (or preserve as `null` but add a conditional helper column `is_first_order` = `1` if `days_since_prior_order` is null, else `0`).
4. **Time & Day Custom Bins**:
   * Create column `is_weekend` = `if [order_dow] <= 1 then 1 else 0`.
   * Create column `is_morning` = `if [order_hour_of_day] >= 6 and [order_hour_of_day] <= 11 then 1 else 0`.
5. **Merge Item Count**: Group `order_products` by `order_id` to get `basket_size`, and merge back into the Orders table.

**M-Code Snippet (FactOrders):**
```powerquery
let
    Source = Csv.Document(File.Contents("C:\Data\orders.csv"),[Delimiter=",", Columns=7, Encoding=1252, QuoteStyle=QuoteStyle.None]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers,{{"order_id", Int64.Type}, {"user_id", Int64.Type}, {"eval_set", type text}, {"order_number", Int64.Type}, {"order_dow", Int64.Type}, {"order_hour_of_day", Int64.Type}, {"days_since_prior_order", type number}}),
    AddWeekend = Table.AddColumn(Typed, "is_weekend", each if [order_dow] = 0 or [order_dow] = 1 then 1 else 0, Int8.Type),
    ReplaceNulls = Table.ReplaceValue(AddWeekend, null, 0, Replacer.ReplaceValue, {"days_since_prior_order"})
in
    ReplaceNulls
```

---

## 3. Data Quality Controls
The following steps are inserted at the end of the load steps in Power Query to monitor data cleanliness:
* **Remove Duplicates**: Applied `Table.Distinct` on `order_id` in `orders` and `(order_id, product_id)` in `order_products`.
* **Referential Check Filter**: Enforced that no item exists with a blank `product_id` or `order_id` by removing null rows from foreign key columns.
