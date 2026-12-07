---
title: Data Serving
---

# Data Serving

**Data serving** is the last stage of the data lifecycle: making data available to the people and systems that
use it. Everything upstream (ingestion, storage, transformation) only has value if the data is served in a way
that people trust and can act on.

## Trust comes first

If users don't trust the data, they won't use it, or they will rebuild their own numbers in a spreadsheet.
Trust is easy to lose and slow to rebuild. It comes from:

- **Correct data**: validated with automated data quality checks.
- **Consistent definitions**: "active user" means the same thing everywhere.
- **Freshness you can see**: users know when the data was last updated.
- **Clear ownership**: users know who to contact when something looks wrong.
- **Reliability**: the dashboard is there every morning, not most mornings.

## Understand the use case and the users

Before serving data, find out:

- **Who will use the data, and how?** An executive glancing at a KPI, an analyst exploring with SQL, a data
  scientist training a model, an application calling an API.
- **What do stakeholders expect?** What decisions will they make with it? How fresh must it be? What happens
  if it's wrong?
- **How will you collaborate with them?** Talk to users early and regularly. A short conversation about how
  the data will be used avoids weeks of building the wrong thing.

## Common ways to serve data

| Use case | Typical form | Examples |
|---|---|---|
| **Analytics and BI** | Curated tables, semantic layer, dashboards | Warehouse tables, Power BI, Looker, Superset |
| **Ad hoc exploration** | SQL access to well-documented tables | Trino, Spark SQL, BigQuery |
| **Machine learning** | Feature tables, training datasets | Feature stores, Parquet or Iceberg tables |
| **Operational use** | Data pushed back into business tools (**reverse ETL**) | Customer segments synced to a CRM |
| **Applications** | Low-latency APIs or key-value stores | REST or GraphQL APIs, Redis, DynamoDB |
| **Data sharing** | Shared tables or files for partners | Delta Sharing, Snowflake data sharing, exports |

A **semantic layer** (or metrics layer) defines business metrics once, in code, so every tool calculates them
the same way.

## Think in data products

A **data product** is a dataset (or model, or API) treated like a product: it has users, an owner, a
documented interface, and quality guarantees. For each data product, ask:

- **What do users accomplish with it?** What decision or action does it enable?
- **Who are the users?** Internal teams or external customers? Their expectations on quality and support are
  very different.
- **What is the outcome and the return on investment?** If nobody can say why it exists, it probably
  shouldn't.

Good data products are discoverable (listed in a catalog), documented, versioned, and monitored. See
[Data Governance](../07-data-governance/index.md).
