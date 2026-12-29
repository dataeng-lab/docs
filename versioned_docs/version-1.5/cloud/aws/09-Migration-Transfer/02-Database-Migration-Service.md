# Database Migration Service (DMS)

DMS copies data from a source database to a target, and can keep copying changes until you cut over. The source stays online during the migration, so downtime is usually just the final switch. Data engineers also use it as a managed change data capture (CDC) pipe from operational databases into S3 or Kinesis.

## How it works

- **Replication instance**: the EC2-based engine that reads from the source and writes to the target. You choose its size and Multi-AZ. **DMS Serverless** sizes capacity for you.
- **Endpoints**: the connection details for the source and the target.
- **Replication task**: what to copy (table mappings, filters, transformations) and how:

| Task type | What it does |
|-----------|--------------|
| **Full load** | One-time copy of the existing data |
| **CDC only** | Streams ongoing changes read from the source's transaction log (binlog, WAL, redo log) |
| **Full load + CDC** | Copies everything, then keeps the target in sync until cutover |

CDC needs log-based change capture turned on at the source, for example `binlog_format=ROW` on MySQL or logical replication on PostgreSQL.

## Homogeneous vs heterogeneous

- **Homogeneous** (same engine, e.g. MySQL to RDS MySQL): DMS moves the data, and the schema carries over. Native tools such as `pg_dump`, `mysqldump` or a read replica are often simpler.
- **Heterogeneous** (e.g. Oracle to Aurora PostgreSQL): convert the schema first, then move the data with DMS.
  - **DMS Schema Conversion**: runs in the console and converts schemas and code objects.
  - **AWS Schema Conversion Tool (SCT)**: desktop app that does the same. It also produces an assessment report of what can't be converted automatically, such as stored procedures and engine-specific features.

DMS moves tables and data. It doesn't migrate secondary indexes, users, stored procedures or triggers. Those come from schema conversion or are created by hand.

## Common targets for data work

- **S3**: writes CSV or Parquet. In CDC mode, each row carries an operation column (I/U/D) that tells you how to merge it downstream, for example into an Iceberg table.
- **Kinesis Data Streams / MSK**: each change becomes a JSON event for streaming consumers.
- **Redshift, OpenSearch, DynamoDB** are also supported.

## Gotchas

- Turn on **data validation** to compare source and target rows. It costs extra load, but catches silent drift.
- Large objects (LOBs) are slow. Use limited LOB mode with a sensible size when you can.
- The replication instance is a single point of throughput. Watch CDC latency in CloudWatch, and size up or split tasks if it grows.
- Keep source logs around long enough for the task to catch up after a pause.
