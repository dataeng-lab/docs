# Glue

- Fully managed **ETL** on a serverless **Spark** platform
- Handles table definitions and ETL
- **Data Catalog:** metadata repository, drop-in replacement for the Hive metastore
  - Hive can use it as its metastore; a Hive metastore can also be imported into Glue
- **Crawlers:** scan data to infer schemas and partitions
  - Partitions follow how your S3 data is organized
- Encryption: server-side at rest, SSL in transit
- Can be event-driven **??**
- Add **DPUs** (data processing units) to speed up the underlying Spark jobs **??**
- Errors go to **CloudWatch**
- Bookmarking ??

## Glue cost and anti-patterns

- Crawlers and ETL jobs billed by the minute
- Data Catalog: first million objects stored and accessed are free
- Development endpoints (for writing ETL code) billed by the minute **???**
- Anti-patterns:
  - Streaming data: Glue is batch-oriented (5-minute minimum interval) => use Kinesis, for example
  - Multiple ETL engines (Hive, ...) => use **EMR**
  - NoSQL databases: Glue targets structured data
