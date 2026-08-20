# Power BI Analytical Data Model

This document outlines the Star Schema design implemented within Power BI to support high-performance analytical reporting.

---

## Star Schema Architecture

The model uses a central Fact table flanked by four Dimension tables to ensure optimized query execution (using filter propagation from dimensions to fact tables).

```mermaid
classDiagram
    direction LR
    class FactOrders {
        +order_id : INT (PK)
        +user_id : INT (FK)
        +order_number : INT
        +order_dow : INT
        +order_hour_of_day : INT
        +days_since_prior_order : DECIMAL
        +is_weekend : INT
        +basket_size : INT
    }
    class FactOrderItems {
        +order_id : INT (FK)
        +product_id : INT (FK)
        +add_to_cart_order : INT
        +reordered : INT
    }
    class DimProduct {
        +product_id : INT (PK)
        +product_name : VARCHAR
        +aisle_id : INT
        +department_id : INT
        +aisle : VARCHAR
        +department : VARCHAR
    }
    class DimCustomer {
        +user_id : INT (PK)
        +total_orders : INT
        +customer_value_tier : VARCHAR
        +is_repeat_customer : INT
    }
    class DimDate {
        +date_key : INT (PK)
        +day_name : VARCHAR
        +weekend_flag : VARCHAR
    }

    FactOrders "1" --> "*" FactOrderItems : order_id
    DimProduct "1" --> "*" FactOrderItems : product_id
    DimCustomer "1" --> "*" FactOrders : user_id
```

---

## Table Schemas & Cardinality

### 1. `FactOrders` (Fact Table)
* **Primary Key**: `order_id`
* **Foreign Keys**: `user_id` (relates to `DimCustomer`)
* **Measures Column Targets**: `basket_size`, `days_since_prior_order`

### 2. `FactOrderItems` (Bridge Fact Table)
* **Keys**: `order_id`, `product_id`
* **Cardinality**: Many-to-One with `FactOrders` and `DimProduct`
* **Measures Column Targets**: `reordered`, `add_to_cart_order`

### 3. `DimCustomer` (Dimension Table)
* **Primary Key**: `user_id`
* **Granularity**: One row per customer
* **Attributes**: `total_orders`, `customer_value_tier` (Low/Medium/High Value), `is_repeat_customer`

### 4. `DimProduct` (Dimension Table)
* **Primary Key**: `product_id`
* **Granularity**: One row per SKU
* **Attributes**: `product_name`, `aisle`, `department`

---

## Relationship Settings

| From (Dimension) | To (Fact) | From Column | To Column | Cardinality | Cross Filter Direction |
|---|---|---|---|---|---|
| `DimCustomer` | `FactOrders` | `user_id` | `user_id` | `1 : N` (One-to-Many) | Single |
| `DimProduct` | `FactOrderItems` | `product_id` | `product_id` | `1 : N` (One-to-Many) | Single |
| `FactOrders` | `FactOrderItems` | `order_id` | `order_id` | `1 : N` (One-to-Many) | Single |

* **Referential Integrity Enforced**: Yes.
* **Inactive Relationships**: None.
