---
title: Data Modeling
---

# Data Modeling

**Data modeling** is deciding how data is structured so that it reflects the real world the way your
organization understands it: its definitions, its workflows and its business rules. A good model means that
"a customer" or "revenue" means the same thing in every report.

Without a model, every analyst rebuilds the same logic slightly differently, and two dashboards show two
different revenue numbers.

## Questions to start with

- **What are you measuring?** Sales, user activity, shipments?
- **Which business problems are you trying to solve?** The model should make those questions easy to answer.
- **How much data is there**, and how fast does it grow?
- **Where does the data come from**, and how clean is it?

## What makes a good model

- **Easy to understand and use**: an analyst can find the right table and write a correct query without
  asking.
- **Scales with change**: large data volumes and new sources can be added without redesigning everything.
- **Predictable performance**: common queries are fast and stay fast.
- **Flexible**, but not at the expense of the points above.

## Three levels of models

Models are usually designed from the most abstract to the most concrete.

| Level | Describes | Audience | Example |
|---|---|---|---|
| **Conceptual** | The main business entities and how they relate | Business and technical people | "A customer places orders. An order contains products." |
| **Logical** | Entities, attributes and relationships, independent of any database | Data modelers, engineers | `Customer(customer_id, name, country)`, one-to-many with `Order` |
| **Physical** | How the model is implemented in a specific system | Engineers | Tables, column types, primary and foreign keys, partitioning, indexes |

## Dimensional modeling

**Dimensional modeling**, popularized by Ralph Kimball, organizes data so it is easy to query for reporting
and analysis. It splits data into two kinds of tables.

### Fact tables

A **fact** is a business event: a sale, a click, a payment. A fact table has one row per event, at a clearly
defined **grain** (for example, "one row per product per order").

A fact row contains:

- **foreign keys** to the dimensions that describe the event (customer, product, date),
- **measures**: numeric values you aggregate (quantity, amount). Some facts have no measures at all and
  simply record that an event happened.

Fact tables are long and narrow: many rows, few columns.

### Dimension tables

A **dimension** describes the context of a fact: *who*, *what*, *where*, *when*. Customers, products, stores
and dates are typical dimensions. Each column of a dimension is an **attribute** (a customer's name, city,
segment).

Dimension tables are short and wide: fewer rows, many descriptive columns. They have:

- a **surrogate key**: a meaningless technical ID used to join with facts,
- the **natural key**: the ID from the source system (a customer number).

Keeping both lets you track history. If a customer moves to another city, you can add a new version of the
row instead of overwriting it, so old sales still show the old city. This technique is called a **slowly
changing dimension (SCD) type 2**.

### Star schema

In a **star schema**, one fact table sits in the middle and joins directly to its dimension tables. Drawn
out, it looks like a star.

```text
             dim_date
                │
dim_customer ── fact_sales ── dim_product
                │
             dim_store
```

The fact table is on the "many" side of each one-to-many relationship: one customer has many sales.

Star schemas are simple to understand and fast to query, because every question needs at most one join per
dimension.

A **snowflake schema** normalizes dimensions further (for example, `dim_product` points to `dim_category`).
It saves a little storage but adds joins, so star schemas are usually preferred for analytics.

## Other approaches

- **Normalized models (3NF, Inmon)**: data is split to remove all redundancy. Good for an integrated
  enterprise warehouse layer, but harder to query directly.
- **Data Vault**: hubs (business keys), links (relationships) and satellites (attributes with history). Good
  for auditability and many changing sources, at the cost of complexity.
- **Wide, denormalized tables (One Big Table)**: everything pre-joined into a single table. Very easy to
  query with modern columnar engines, but harder to keep consistent.

Many platforms combine them: a normalized or Data Vault layer for integration, and star schemas or wide tables
for consumption. See [the medallion architecture](../02-storage/02-data-lake.md#the-medallion-architecture).
