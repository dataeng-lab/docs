# Azure Databricks

Azure Databricks is the Databricks lakehouse platform sold and supported as a first-party Azure service. It runs Apache Spark, Delta Lake and Databricks SQL on data stored in your ADLS Gen2 account. It's the usual choice on Azure for large-scale data engineering, streaming and ML with code.

## Architecture

- **Workspace:** the environment for notebooks, jobs, SQL, dashboards and ML. Billing and identity come from Azure; users sign in with [Entra ID](../01-Identity-Security/00-entra-id.md).
- **Control plane:** run by Databricks (web app, job scheduler, notebooks, cluster manager).
- **Compute plane:**
  - **Classic:** clusters run as VMs in a managed resource group in your subscription, optionally in your own VNet (VNet injection).
  - **Serverless:** compute runs in Databricks' account in the same region, starts in seconds, and you don't manage VMs.
- Data stays in your storage accounts.

## Compute

| Type | Use for |
|---|---|
| All-purpose cluster | Interactive notebooks, shared by a team |
| Job cluster | Created for one job run, then terminated. Cheaper per DBU |
| Serverless compute for notebooks and jobs | No cluster config, fast start, billed per use |
| SQL warehouse (classic, pro, serverless) | SQL queries, BI tools and dashboards. Serverless is the usual choice |

- Use autoscaling and auto-termination on interactive clusters so idle clusters don't run all night.
- Use cluster policies to limit sizes and enforce tags.

## Unity Catalog

Unity Catalog is the governance layer for all data and AI assets in an account.

- Hierarchy: **metastore** (one per region) → **catalog** → **schema** → **tables, views, volumes, functions, models**.
- **Managed tables** live in storage Unity Catalog manages. **External tables** point to paths you manage.
- **Volumes** govern non-tabular files (CSV drops, images).
- Access to storage goes through **storage credentials** (on Azure, an access connector with a managed identity that has RBAC on the storage account) and **external locations** (a storage path plus a credential). No account keys in notebooks.
- Fine-grained permissions with `GRANT`, row filters and column masks, automatic **lineage** down to columns, audit logs.
- Replaces the old per-workspace Hive metastore. New workspaces are enabled for Unity Catalog by default.

## Delta Lake

Delta Lake is the default table format: Parquet files plus a transaction log (`_delta_log`).

- **ACID transactions** on object storage, so concurrent readers and writers don't see partial results.
- **Time travel** to older versions, for audits, debugging and rollback.
- `MERGE` for upserts and SCD, `UPDATE`, `DELETE`.
- Schema enforcement and controlled schema evolution.
- One table for batch and streaming reads and writes.

```sql
-- Read the table as it was
SELECT * FROM sales.orders VERSION AS OF 42;
SELECT * FROM sales.orders TIMESTAMP AS OF '2026-11-01';

-- Undo a bad load
RESTORE TABLE sales.orders TO VERSION AS OF 42;
```

In PySpark: `spark.read.option("versionAsOf", 42).table("sales.orders")`, or `timestampAsOf`.

Maintenance:

- **OPTIMIZE** compacts small files. **Liquid clustering** (`CLUSTER BY`) is the recommended way to organize data for new tables; **Z-ORDER** is the older technique.
- **VACUUM** deletes files no longer referenced. Default retention is 7 days; time travel only works as far back as the files kept.
- **Predictive optimization** can run OPTIMIZE and VACUUM automatically on managed tables.
- **Change data feed** records row-level changes for downstream incremental processing.
- **UniForm** lets Iceberg readers read Delta tables. See the [Iceberg section](../../../data/06-apache-iceberg/01-architecture.md).

## Pipelines and ingestion

- **Auto Loader** (`cloudFiles`) incrementally ingests new files from cloud storage, tracks what it has processed and handles schema evolution.
- **Lakeflow Declarative Pipelines** (formerly Delta Live Tables): declare tables and their transformations in SQL or Python. Databricks manages dependencies, retries, data quality expectations and incremental processing.
- **Lakeflow Jobs** (formerly Workflows): orchestrate notebooks, SQL, pipelines and dbt tasks with dependencies, schedules and triggers.
- **Lakeflow Connect:** managed connectors that ingest from databases and SaaS apps.
- Structured Streaming for custom streaming jobs. See [Spark Structured Streaming](../../../data/04-apache-spark/07-structured-streaming.md).

## SQL and BI

- Databricks SQL runs on SQL warehouses with the Photon engine.
- **AI/BI dashboards** (formerly Lakeview) and Genie spaces for natural-language questions.
- Power BI connects through the Databricks connector, with DirectQuery or import.

## Pricing

- You pay **DBUs** (Databricks Units) per hour, at a rate that depends on compute type and tier, **plus** the Azure VMs for classic compute. Serverless includes the infrastructure in the DBU price.
- Jobs compute is cheaper than all-purpose compute for the same work, so schedule production work as jobs.
- Premium tier is needed for Unity Catalog, role-based access and Databricks SQL.

## Databricks, Synapse Spark and Fabric Spark

| | Azure Databricks | Synapse Spark pools | Fabric Spark |
|---|---|---|---|
| Model | PaaS, classic or serverless compute | PaaS pools in a workspace | SaaS, capacity-based |
| Runtime | Databricks Runtime with Photon | Open-source Spark | Fabric runtime with native execution engine |
| Governance | Unity Catalog | Workspace and lake database | OneLake security and Purview |
| Strengths | Performance, streaming, ML, multi-cloud | Close to Synapse SQL | One platform with Power BI and OneLake |
| Investment | Very active | Low | Very active |

## Gotchas

- Interactive clusters left running are the classic cost leak. Set auto-termination.
- Many small files hurt performance. Use Auto Loader and OPTIMIZE or liquid clustering.
- Running VACUUM with a very short retention breaks time travel and can break long-running readers.
- For general Spark concepts (partitions, shuffles, tuning), see the [Apache Spark section](../../../data/04-apache-spark/01-introduction.md).
