# Athena

Athena runs SQL directly on files in S3. You don't load data or run a cluster. It's the default tool for ad-hoc queries, log analysis and light reporting on a data lake. The engine is based on Trino (engine version 3; the first versions used Presto), and table definitions come from the Glue Data Catalog.

## How it works

- Schema on read: a table is a definition in the [Glue Data Catalog](./01-Glue.md) pointing at an S3 prefix. The files stay where they are.
- Formats: CSV, TSV, JSON, Parquet, ORC, Avro, plus text formats you can parse with a SerDe (logs, for example).
- Table formats: Apache Iceberg (read and write), Apache Hudi and Delta Lake (read).
- Results are written as CSV to an S3 location set on the workgroup.

## Workgroups

A workgroup groups queries by team or application. Use it to:

- Set the query result location and its encryption.
- Cap the amount of data scanned per query, or per workgroup over a time window.
- Split costs and CloudWatch metrics by team.
- Choose the engine version, or switch to Apache Spark.

## Pricing

- **On-demand:** $5 per TB scanned, with a 10 MB minimum per query.
  - DDL statements (`CREATE`, `ALTER`, `DROP`) and failed queries are free.
  - Cancelled queries are billed for the data scanned before the cancel.
- **Capacity reservations:** pay per DPU-hour for dedicated capacity. Useful when query volume is steady and high, or when you need guaranteed concurrency.
- S3 storage, S3 requests and Glue Catalog usage are billed separately.

Since you pay for bytes read, cost and speed improve together: anything that makes Athena read less makes it cheaper.

## Performance

- **Columnar formats:** Parquet or ORC. Athena reads only the columns the query uses. This often cuts the data scanned by 30–90%.
- **Compression:** Snappy or ZSTD for Parquet; gzip works for text but isn't splittable.
- **Partitioning:** lay data out as `s3://bucket/table/dt=2026-12-08/` and filter on the partition column in `WHERE`.
- **Partition projection:** Athena computes partition values from table properties instead of looking them up in the Catalog. It's faster for tables with many partitions, and you don't need `MSCK REPAIR TABLE` or crawlers to add new ones.
- **File size:** aim for files of roughly 128 MB or more. Thousands of tiny files slow every query down.
- Only select the columns you need, and add `LIMIT` when exploring.

### Converting raw data with CTAS

`CREATE TABLE AS SELECT` writes the result of a query as a new table, in the format you choose. It's the quickest way to turn raw CSV/JSON into partitioned Parquet:

```sql
CREATE TABLE analytics.events_parquet
WITH (
  format = 'PARQUET',
  write_compression = 'SNAPPY',
  external_location = 's3://my-lake/curated/events/',
  partitioned_by = ARRAY['dt']
) AS
SELECT user_id, event_type, payload, dt
FROM raw.events_json;
```

Use `INSERT INTO ... SELECT` to append new partitions later. A single CTAS or INSERT writes at most 100 partitions.

## Iceberg tables

With Iceberg, Athena can modify data and not only read it:

- `INSERT`, `UPDATE`, `DELETE` and `MERGE INTO`.
- Time travel: `FOR TIMESTAMP AS OF` or `FOR VERSION AS OF`.
- `OPTIMIZE` (compaction) and `VACUUM` (expire old snapshots).

See the site's [Iceberg notes](../../../data/06-apache-iceberg/01-architecture.md) for how the format works.

## Other features

- **Federated queries:** data source connectors run as Lambda functions and let Athena query DynamoDB, RDS, Redshift, CloudWatch Logs, on-premises databases and more, and join them with S3 data.
- **Athena for Apache Spark:** run PySpark notebooks on demand inside Athena, billed per DPU-hour. Good for exploration; real pipelines usually go to Glue or EMR.
- **Saved queries and prepared statements** (parameterized queries).

## Security

- Access control: IAM policies on Athena, Glue Catalog and the S3 data. Use [Lake Formation](./10-Lake-Formation.md) for table, column and row-level permissions.
- Cross-account access: a bucket policy on the data, or Lake Formation sharing.
- Query results can be encrypted with SSE-S3, SSE-KMS or CSE-KMS (set on the workgroup).
- Athena reads encrypted source data (SSE-S3, SSE-KMS) transparently, given KMS permissions.
- Traffic between Athena and S3 uses TLS.

## When not to use it

- Dashboards for many users: put [QuickSight](./09-QuickSight.md) on top of it (SPICE caches the data), or use Redshift.
- Heavy, scheduled ETL: [Glue](./01-Glue.md) or [EMR](./02-EMR.md) give you more control over resources and retries.
- Low-latency lookups or high-concurrency serving: use a database.
