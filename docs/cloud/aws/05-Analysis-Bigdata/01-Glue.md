# Glue

- Fully managed ETL
- Table definition and ETL
- Glue crawler will extract partitions based on how your S3 data is organized
- You can use Glue metadata catalog as metastore for Hive, inversely we can import Hive metastore to Glue
- Runs on serverless **Spark** platform
- Encryption:
  - Server-side (at rest)
  - SSL (in transit)
- Can be event-driven **??**
- Can provision additional **DPUs** (data processing units) to increase performance of underlying Spark jobs **??**
- Errors reported to **CloudWatch**
- **Data Catalog:** metadata repository that can serve as drop-in replacement for Hive metastore
- **Crawlers:** programs that run through data to infer schemas and partitions
- Bookmarking ??

## Glue cost and anti-patterns

- Billed by the minute for crawler and ETL jobs
- First million objects stored and accessed are free for the Glue Data Catalog
- Development endpoints for developing ETL code charged by the minute **???**
- Anti-patterns:
  - Streaming data (Glue is batch oriented, minimum 5 minutes interval) => use for example Kinesis instead
  - Multiple ETL engines (if we'll use multiple engines, Hive ...) => use EMR service instead
  - NoSQL databases (Glue objective is to work with structured data)
