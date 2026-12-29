---
title: Warehouse & Lakehouse Access Control
---

# Warehouse & Lakehouse Access Control

Warehouses and lakehouses are where most people touch data, so this is where fine-grained authorization matters
most: who can see which **tables**, which **rows**, and which **columns**.

## Layers of access control

| Granularity | Question | Typical mechanism |
|---|---|---|
| **Object** | Can this role query `finance.invoices`? | `GRANT SELECT ON TABLE ...` / catalog permissions |
| **Row** | Which rows can this user see? | Row access policies / row filters / secure views |
| **Column** | Can this user see `salary` in clear text? | Column masking policies, column-level grants, policy tags |
| **Attribute/tag** | Apply rules to every column tagged `pii`? | Tag-based (ABAC) policies |

## A role model that scales

```
IdP groups ──SCIM──►  functional roles        ──►  access roles             ──►  objects
(okta: fin-analysts)   (FINANCE_ANALYST)          (FINANCE_READ, PII_READER)     (schemas, tables)
```

- **Access roles** hold privileges on objects (`FINANCE_READ` = `SELECT` on schema `finance`).
- **Functional roles** represent jobs and inherit access roles. Users only ever get functional roles, through
  IdP groups.
- **Service roles** for pipelines (`ETL_ORDERS`), separate from human roles, with write access only to the schemas
  each pipeline owns.
- Grant on **schemas** with **future grants**, so new tables are covered automatically. Avoid per-table grants.
- Manage all of it **as code** (Terraform, Permifrost, dbt `grants`, SQL migrations) and review changes.

```sql
-- Snowflake example
CREATE ROLE finance_read;
GRANT USAGE ON DATABASE analytics TO ROLE finance_read;
GRANT USAGE ON SCHEMA analytics.finance TO ROLE finance_read;
GRANT SELECT ON ALL TABLES IN SCHEMA analytics.finance TO ROLE finance_read;
GRANT SELECT ON FUTURE TABLES IN SCHEMA analytics.finance TO ROLE finance_read;

CREATE ROLE finance_analyst;
GRANT ROLE finance_read TO ROLE finance_analyst;
```

## Row-level security

Restrict rows by user attributes, for example country managers seeing only their country.

```sql
-- Snowflake: mapping table + row access policy
CREATE ROW ACCESS POLICY governance.rap_country AS (row_country STRING) RETURNS BOOLEAN ->
  IS_ROLE_IN_SESSION('GLOBAL_SALES')
  OR EXISTS (
    SELECT 1 FROM governance.user_country_map m
    WHERE m.role_name = CURRENT_ROLE() AND m.country = row_country
  );

ALTER TABLE sales.orders ADD ROW ACCESS POLICY governance.rap_country ON (country);
```

```sql
-- Databricks Unity Catalog
CREATE FUNCTION governance.country_filter(country STRING)
  RETURN is_account_group_member('global_sales')
      OR (country = 'FR' AND is_account_group_member('sales_fr'));

ALTER TABLE sales.orders SET ROW FILTER governance.country_filter ON (country);
```

```sql
-- BigQuery
CREATE ROW ACCESS POLICY fr_only ON sales.orders
GRANT TO ('group:sales-fr@example.com')
FILTER USING (country = 'FR');
```

PostgreSQL has `CREATE POLICY` with `ALTER TABLE ... ENABLE ROW LEVEL SECURITY`. Trino/Starburst, Ranger, and Lake
Formation (data cell filters) offer equivalents.

## Column-level security

- **Masking policies**: see [Masking & Tokenization](../04-data-protection/03-tokenization-masking.md#dynamic-masking).
- **Column-level grants**: `GRANT SELECT (id, amount) ON orders TO ...` (Postgres, Redshift, Lake Formation).
- **Policy tags** (BigQuery) and **tag-based masking** (Snowflake, Unity Catalog ABAC, Lake Formation LF-Tags):
  attach the policy to a classification tag once, and every tagged column is protected.

## Lakehouse specifics

In a lakehouse, the data lives as files in object storage, so **two paths to the same data exist**: the governed
table interface, and the raw files.

- Enforce access through a **catalog** that vends scoped, short-lived storage credentials to engines: **Unity
  Catalog**, **AWS Lake Formation**, **Apache Polaris / Iceberg REST catalogs** with credential vending, Snowflake
  Horizon for Iceberg tables.
- **Lock down direct bucket access**: only the catalog's service identity, plus a break-glass role, can read the
  table locations. Otherwise row and column policies can be bypassed simply by reading the Parquet files.
- Engines must enforce the catalog's fine-grained policies. Check which engines (Spark, Trino, Athena, EMR,
  Snowflake) support row filters and column masks for your catalog, and block the ones that do not.

## Views and data products

- **Secure views** (Snowflake `SECURE VIEW`, BigQuery authorized views) expose a filtered or aggregated subset
  without granting access to the underlying table, and without leaking the view definition or using optimiser
  tricks.
- Data sharing (Snowflake shares, Delta Sharing, BigQuery Analytics Hub): share curated, minimised datasets, apply
  row/column policies, and audit consumer access.

## Hygiene

- Remove `PUBLIC` grants and default broad roles. Restrict `ACCOUNTADMIN` / metastore admin to a handful of
  people, with MFA.
- Use **service users with key-pair or OAuth authentication** for tools and pipelines. Disable password-only
  users.
- Review grants regularly: unused roles, users with no recent logins, direct grants that bypass the role model.
- Monitor query history for large exports, access to restricted tags, and use of admin roles.
