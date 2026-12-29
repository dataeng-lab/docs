# BigQuery

BigQuery is Google Cloud's serverless data warehouse. You load or point it at data, run SQL, and pay either for the bytes your queries scan or for reserved compute; there are no clusters to size. It's the default place to land analytical data on GCP, and most other data services (Dataflow, Pub/Sub, Datastream, Looker) write to it or read from it.

AWS equivalent: [Redshift](../../aws/06-Analysis-Bigdata/03-Redshift.md) plus [Athena](../../aws/06-Analysis-Bigdata/00-Athena.md). Azure equivalent: [Microsoft Fabric](../../azure/06-Analytics/03-microsoft-fabric.md) warehouse.

## Architecture

- **Storage and compute are separate.** Tables live in Google's distributed file system (Colossus) in a columnar format (Capacitor), replicated within the dataset's location. Queries run on the Dremel engine using **slots** (units of CPU, memory and shuffle) allocated per query.
- Because compute isn't tied to storage, a query can use thousands of slots for a few seconds and then release them. Storage grows without any resizing.
- Columnar storage means a query reads only the columns it references. That's why `SELECT *` is expensive and selecting three columns is cheap.

## Resource model

- **Project → dataset → tables, views, routines (UDFs, procedures), models.**
- A **dataset** has a fixed **location** (a region like `europe-west1` or a multi-region like `EU` or `US`). You can't join tables across locations, and you can't change a dataset's location after creation (copy it instead).
- Fully qualified name: `` `project.dataset.table` ``.

## Table types

| Type | What it is | Use it for |
|---|---|---|
| Native table | Data stored in BigQuery storage | Most analytical tables |
| External table | Data stays in Cloud Storage, Bigtable or Google Drive; BigQuery reads it at query time | Occasional queries over files, staging |
| BigLake / Lakehouse table | External table over Cloud Storage with BigQuery's fine-grained security and caching; supports Apache Iceberg | Open-format lakehouse data shared with Spark. See [Knowledge Catalog and Lakehouse](./06-knowledge-catalog.md) |
| View | Saved query, no storage | Reuse logic, restrict columns |
| Materialized view | Precomputed and incrementally refreshed results | Repeated aggregations on large tables |
| Table snapshot / clone | Read-only point-in-time copy / writable copy, both billed only for changed data | Backups, test environments |

**Time travel** lets you query a table as it was up to 7 days ago (configurable from 2 to 7 days): `SELECT * FROM t FOR SYSTEM_TIME AS OF TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)`.

## Loading data

- **Batch loads** from Cloud Storage or local files (CSV, JSON, Avro, Parquet, ORC). Loads using the shared slot pool are **free**; you pay only for storage.
- **Streaming** with the **Storage Write API** (the recommended path, exactly-once with committed streams). The legacy `insertAll` streaming API still works but costs more.
- **BigQuery Data Transfer Service** for scheduled imports from SaaS apps, Amazon S3, Redshift and others. See [Data integration](./05-data-integration.md).
- **Pub/Sub BigQuery subscriptions**, **Dataflow** and **Datastream** (CDC) write directly into tables.

```bash
# Load all yearly files from a bucket, with an inline schema.
bq load --source_format=CSV names.baby_names \
  "gs://my-bucket/names/yob*.txt" \
  name:STRING,gender:STRING,count:INTEGER
```

## Exporting data

- Export to Cloud Storage in CSV, JSON (newline-delimited), Avro or Parquet.
- A single exported file is limited to 1 GB. For larger tables, use a wildcard URI (`gs://bucket/path/part-*.parquet`) and BigQuery writes as many files as needed.
- `bq extract` or the `EXPORT DATA` SQL statement, which can export the result of any query:

```sql
EXPORT DATA OPTIONS (
  uri = 'gs://my-bucket/exports/orders-*.parquet',
  format = 'PARQUET',
  overwrite = true
) AS
SELECT * FROM shop.orders WHERE order_date >= '2026-01-01';
```

- Spark on Dataproc reads and writes BigQuery directly through the **BigQuery connector** (Storage Read and Write APIs), so there's no need to export files first.

## Partitioning and clustering

**Partitioning** splits a table into segments so queries that filter on the partition column only read the matching partitions.

- **Time-unit column**: a `DATE`, `TIMESTAMP` or `DATETIME` column, by hour, day, month or year.
- **Ingestion time**: the pseudo-column `_PARTITIONTIME`, set when rows arrive.
- **Integer range**: an integer column split into ranges.
- Set `require_partition_filter = true` on large tables so nobody accidentally scans everything. Set `partition_expiration_days` to drop old partitions automatically.
- There's a limit on partitions per table (thousands, not millions), so don't partition by hour over many years.

**Clustering** sorts the data inside each partition (or the whole table) by up to **four columns**. BigQuery keeps metadata on each storage block, so a filter on a clustering column skips blocks that can't match (block pruning). BigQuery re-clusters automatically in the background, at no cost.

- Partition on the column you almost always filter by date or time. Cluster on columns used in filters, joins or aggregations with many distinct values (customer ID, country, status).
- Clustering alone works well for small tables or when no good partition column exists.
- With clustering, the bytes estimate before a query is an upper bound; the actual bytes billed can be lower.

```sql
CREATE TABLE covid.oxford_policy_tracker
PARTITION BY date
CLUSTER BY alpha_3_code
OPTIONS (
  partition_expiration_days = 1080,
  require_partition_filter = true
) AS
SELECT *
FROM `bigquery-public-data.covid19_govt_response.oxford_policy_tracker`
WHERE alpha_3_code NOT IN ('GBR', 'BRA', 'CAN', 'USA');
```

## Nested and repeated fields

- BigQuery prefers denormalized tables. A `STRUCT` column groups related fields; an `ARRAY` column holds repeated values, such as the line items of an order inside the order row.
- This avoids joins between huge tables while keeping data organized. Use `UNNEST` to flatten arrays:

```sql
SELECT o.order_id, item.sku, item.quantity
FROM shop.orders AS o, UNNEST(o.items) AS item
WHERE o.order_date = '2026-03-01';
```

## DML and transactions

- BigQuery supports `INSERT`, `UPDATE`, `DELETE` and `MERGE`, plus multi-statement transactions. Tables aren't append-only.
- DML is built for bulk changes, not row-by-row OLTP traffic. Batch your updates (a daily `MERGE` from a staging table) rather than issuing thousands of single-row updates.
- **Change data capture** tables (with a primary key and `_CHANGE_TYPE` from the Storage Write API) let BigQuery apply upserts and deletes from a CDC stream.

## Query caching

- Query results are cached for about 24 hours. Rerunning the same query returns the cached result for free.
- The cache isn't used when the query uses non-deterministic functions (`CURRENT_TIMESTAMP()`, `RAND()`), when the underlying tables changed, or when the query writes to a destination table.
- Results are cached per user; another user running the same query doesn't get your cached result.

## Pricing

**Compute**, two models:

| | On-demand | Capacity (editions) |
|---|---|---|
| You pay for | Bytes processed by each query (per TiB) | Slot-hours, with autoscaling between a baseline and a maximum |
| Free tier | First 1 TiB per month | None |
| Best for | Spiky or small workloads, ad-hoc analysis | Steady heavy use, predictable cost |
| Editions | n/a | Standard, Enterprise, Enterprise Plus (features like CMEK, BigQuery ML and BI Engine vary by edition) |

Capacity pricing replaced the old flat-rate model in July 2023. You buy **reservations**, assign projects to them, and can commit for one or three years for a discount.

**Storage:**

- **Active** storage, and **long-term** storage for table partitions not modified for 90 days, at about half the price. Nothing to do; it's automatic.
- Choose **logical** (uncompressed bytes) or **physical** (compressed bytes, plus time-travel and fail-safe storage) billing per dataset. Physical is often cheaper for well-compressed data.

**Other:** streaming inserts and Storage Write API, data transfer between locations, BI Engine reservations.

## Cost and performance habits

- Select only the columns you need. `SELECT *` reads every column.
- **`LIMIT` doesn't reduce bytes scanned** on regular tables; the full columns are still read. Use partition filters and `WHERE` instead.
- Filter on partition and clustering columns, and filter as early as possible.
- Use `--dry_run` (or the query validator in the console) to see how many bytes a query will process before running it.
- Set **maximum bytes billed** on queries, or custom quotas per user or project, to cap runaway costs.
- For joins, put the largest table first and filter both sides before joining. The optimizer handles most join orders, but pre-aggregating before a join often helps.
- Explicit `JOIN ... ON` vs a `WHERE` join condition makes no performance difference; prefer `JOIN ... ON` for readability. Avoid accidental cross joins.
- Denormalize with nested fields rather than splitting into many small tables.
- Prefer approximate functions (`APPROX_COUNT_DISTINCT`) when an exact answer isn't needed.

## Security

- **IAM** at project, dataset, table and view level. Common roles: `roles/bigquery.dataViewer`, `dataEditor`, `jobUser` (run queries), `user`, `admin`. Note that running a query needs `jobUser` in the project paying for it, separate from read access to the data. See [IAM](../01-Security/00-iam.md).
- **Authorized views** and **authorized datasets**: share a view's results without granting access to the underlying tables.
- **Row-level security**: row access policies that filter rows by user or group.
- **Column-level security**: tag sensitive columns with **policy tags** from a taxonomy; only users with the Fine-Grained Reader role on the tag can read them. **Dynamic data masking** shows masked values (hashed, nullified, partial) to other users instead of denying access.
- Encryption at rest is always on; use **CMEK** with Cloud KMS if you need to control the keys. See [Cloud KMS and Secret Manager](../01-Security/01-kms-secrets.md).
- **VPC Service Controls** put a perimeter around BigQuery to block data exfiltration to other projects. See [Security services](../01-Security/02-security-services.md).

## Querying data outside BigQuery

- **External tables** over Cloud Storage (Parquet, ORC, Avro, CSV, JSON, Iceberg), Bigtable and Google Sheets.
- **Federated queries** to Cloud SQL, Spanner and AlloyDB with `EXTERNAL_QUERY`. The query runs in the source database and the result comes back to BigQuery. No temporary copy is kept beyond normal query caching.

```sql
SELECT * FROM EXTERNAL_QUERY(
  'my-project.eu.my-cloudsql-connection',
  'SELECT id, status FROM orders WHERE updated_at > NOW() - INTERVAL 1 DAY');
```

- **BigQuery Omni** runs BigQuery queries on data in Amazon S3 or Azure Blob Storage, in those clouds.

## Other features

- **BI Engine**: in-memory acceleration for dashboards (Looker Studio, Looker, Connected Sheets). You reserve memory per project and location.
- **Search indexes** speed up text and needle-in-a-haystack lookups (`SEARCH()` function) over logs and similar data.
- **UDFs**: SQL or JavaScript functions, temporary or persistent. JavaScript UDFs allow loops and logic that SQL can't express, at some performance cost. **Remote functions** call a Cloud Run function from SQL.
- **Scheduled queries** run SQL on a schedule, for simple transformations without an orchestrator. Dataform (SQL workflows with dependencies and tests) handles larger transformation projects.
- **Gemini in BigQuery** writes and explains SQL from natural language, and **data canvas** lets you explore data visually with prompts.

## BigQuery ML

Create, train and use ML models with SQL, without moving data out of BigQuery.

- Model types: linear and logistic regression, k-means clustering, boosted trees and random forests (XGBoost), deep neural networks, matrix factorization (recommendations), **ARIMA_PLUS** for time series forecasting, and imported TensorFlow or ONNX models.
- **Remote models** call Vertex AI endpoints or Gemini models from SQL (for example `ML.GENERATE_TEXT` to summarize or classify text). See [Vertex AI](../10-AI/00-vertex-ai.md).
- Hyperparameters can be set manually or tuned automatically.
- Workflow: prepare the data in a table, `CREATE MODEL`, `ML.EVALUATE`, then `ML.PREDICT`:

```sql
CREATE OR REPLACE MODEL shop.churn_model
OPTIONS (model_type = 'logistic_reg', input_label_cols = ['churned']) AS
SELECT tenure_months, plan, monthly_spend, churned
FROM shop.customers_training;

SELECT * FROM ML.EVALUATE(MODEL shop.churn_model);

SELECT customer_id, predicted_churned, predicted_churned_probs
FROM ML.PREDICT(MODEL shop.churn_model,
  (SELECT customer_id, tenure_months, plan, monthly_spend FROM shop.customers));
```

## Monitoring

- Every job is recorded in `INFORMATION_SCHEMA.JOBS` (per region). Use it to find expensive queries and heavy users:

```sql
SELECT user_email, query, total_bytes_billed / POW(1024, 4) AS tib_billed
FROM `region-eu`.INFORMATION_SCHEMA.JOBS
WHERE creation_time > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
  AND job_type = 'QUERY'
ORDER BY total_bytes_billed DESC
LIMIT 20;
```

- The **query execution graph** in the console shows each stage, how long it took, slot time, and bytes shuffled. Look for stages with heavy skew (one worker much slower than the average) or large shuffles.
- **Cloud Monitoring** has metrics for slot usage, query counts and reservation utilization; **Cloud Audit Logs** record who ran what (data access logs) and who changed what (admin activity).

## bq command line

```bash
bq mk --dataset --location=EU my_project:analytics          # create a dataset
bq ls analytics                                             # list tables
bq show --schema --format=prettyjson analytics.orders       # show a schema
bq query --use_legacy_sql=false \
  'SELECT status, COUNT(*) FROM analytics.orders GROUP BY status'
bq query --use_legacy_sql=false --dry_run 'SELECT * FROM analytics.orders'  # bytes estimate
bq extract --destination_format=PARQUET \
  analytics.orders "gs://my-bucket/exports/orders-*.parquet"
```

Always pass `--use_legacy_sql=false` (or set it in `~/.bigqueryrc`): legacy SQL is still the default for `bq query`. See [Tools](../09-Deployment/02-tools.md).

## When not to use it

- **OLTP workloads** with many small reads and writes per second: use Cloud SQL, AlloyDB, Spanner or Firestore. See [Choosing a database](../05-Databases/00-choosing-a-database.md).
- **Low-latency key lookups** at very high throughput (single-digit milliseconds): use [Bigtable](../05-Databases/04-bigtable.md).
- **Complex non-SQL processing** (custom libraries, graph algorithms, ML training at scale): use Dataproc (Spark) or Dataflow, and keep BigQuery as the storage and serving layer.
