# Redshift

Redshift is AWS's data warehouse: a massively parallel, columnar SQL database built for analytical queries over large volumes, from gigabytes to petabytes. Use it when you need fast, repeatable queries for BI and reporting, with many concurrent users. For occasional queries on raw S3 data, [Athena](./00-Athena.md) is simpler.

## Architecture

![Redshift architecture](screenshots/redshift_archi.PNG)

- **Leader node:** receives queries, builds the plan, sends compiled code to the compute nodes and merges results. You don't pay for it separately.
- **Compute nodes:** store data and run the query in parallel. Each node is split into **slices**, and each slice gets a share of the data and the work.
- **Columnar storage:** a query reads only the columns it needs. Each column gets its own compression encoding, which cuts disk I/O.
- **Zone maps instead of indexes:** Redshift has no traditional indexes. It keeps the min and max values of each 1 MB block and skips blocks that can't match the filter. Sort keys make this work well.

## Provisioned vs Serverless

| | Provisioned (RA3) | Serverless |
|---|---|---|
| Capacity | You choose node type and count | Measured in RPUs (Redshift Processing Units), scales automatically |
| Billing | Per node-hour (reserved nodes cheaper) | Per RPU-hour while queries run, plus storage |
| Fits | Steady, predictable workloads | Spiky or unpredictable workloads, new projects |

RA3 nodes use **Redshift Managed Storage**: data lives in S3 with a local SSD cache, so compute and storage scale independently. Older DC2 nodes keep everything on local SSD.

## Table design

### Distribution styles

The distribution style decides which slice stores each row. The goal is to avoid moving data across nodes during joins.

| Style | How rows are placed | Use when |
|---|---|---|
| **AUTO** (default) | Redshift picks and adjusts over time | You're not sure. Usually the right start |
| **EVEN** | Round-robin | The table isn't joined, or there's no good key |
| **KEY** | Rows with the same value of one column go to the same slice | Large tables joined on that column (fact and big dimension) |
| **ALL** | A full copy on every node | Small, rarely updated dimension tables |

A KEY column with skewed values (a few values hold most rows) overloads some slices. Check skew in `SVV_TABLE_INFO`.

### Sort keys

- **Compound** (default): sorted by columns in the order listed. Best when filters use the leading column, typically a date.
- **Interleaved:** equal weight to each column. Rarely worth it: loads and vacuums are slower.
- **AUTO:** Redshift picks the sort key from your query patterns.

### Maintenance

- `VACUUM` re-sorts rows and reclaims space from deleted rows; `ANALYZE` refreshes statistics for the planner.
- Both run automatically in the background now. Run them by hand after big loads or deletes if queries slow down.

## Loading and unloading

`COPY` is the fast way to load data. It reads files in parallel across slices, so split input into several files of similar size (a multiple of the number of slices).

```sql
COPY sales
FROM 's3://my-bucket/sales/2026/12/'
IAM_ROLE 'arn:aws:iam::123456789012:role/RedshiftLoadRole'
FORMAT AS PARQUET;
```

- Sources: S3, DynamoDB, EMR, remote hosts over SSH.
- A manifest file is optional. Use one to load an exact list of files instead of everything under a prefix.
- Avoid single-row `INSERT`s for bulk data; they're slow.
- **Auto-copy** can watch an S3 prefix and load new files as they arrive.
- `UNLOAD` exports query results to S3, in Parquet or CSV, optionally partitioned.

## Querying data outside Redshift

- **Redshift Spectrum:** query files in S3 through external tables in the Glue Data Catalog, and join them with local tables. Billed per TB scanned, like Athena.
- **Federated queries:** query live data in RDS or Aurora PostgreSQL and MySQL.
- **Zero-ETL integrations:** Aurora, RDS and DynamoDB replicate into Redshift in near real time, without a pipeline to build.
- **Data sharing:** give other clusters or accounts live, read-only access to your data without copying it.

## Performance and concurrency

- **Workload management (WLM):** queues that split memory and concurrency between workloads. Automatic WLM with query priorities is the usual setup.
- **Concurrency scaling:** adds temporary capacity when queues fill up. Some free credits accrue daily.
- **Materialized views:** precompute expensive joins and aggregations; can refresh automatically.
- **Result cache:** repeated identical queries return instantly if data hasn't changed.
- **Short query acceleration:** routes quick queries ahead of long ones.

## Backups and disaster recovery

- **Automated snapshots:** incremental, roughly every 8 hours or every 5 GB of changes per node. Retention 1 to 35 days (default 1). Serverless uses recovery points instead.
- **Manual snapshots:** kept until you delete them.
- Restoring creates a **new cluster**, or you can restore a single table.
- Snapshots can be copied to another Region automatically for DR.
- **Multi-AZ** deployments (RA3) keep compute in two AZs and fail over automatically.

## Security

- Runs in a VPC. Enhanced VPC routing forces `COPY` and `UNLOAD` traffic through your VPC.
- Encryption at rest with KMS; TLS in transit.
- IAM roles for access to S3 and other services; database users or IAM-based authentication for SQL access.
- Row-level security, column-level grants, dynamic data masking.

## Other features

- **Redshift ML:** `CREATE MODEL` trains a model in SageMaker from a SQL query and exposes it as a SQL function.
- **Query editor v2:** browser-based SQL editor.
- **Streaming ingestion** from Kinesis Data Streams and MSK into materialized views.

## When not to use it

- OLTP workloads (many small reads and writes): use RDS, Aurora or DynamoDB.
- Small datasets or occasional queries: Athena costs nothing when idle.
