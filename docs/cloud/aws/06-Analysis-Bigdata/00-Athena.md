# Athena

- Serverless **SQL** queries on **S3** data (built on **Apache Presto**)
- Schema on read
- Formats:
  - CSV
  - JSON
  - Parquet (columnar, splittable)
  - ORC (columnar, splittable)
  - Avro (row-based, splittable)
  - XML
- Handles structured, semi-structured and unstructured data
- Pricing: fixed amount per TB scanned
- Use cases: BI, analytics, reporting, log queries, ad-hoc queries
- Picks up tables from **Glue** automatically and makes them queryable

## Performance

- **Use columnar formats** (Parquet or ORC) to scan less; convert with Glue
- **Compress data** for smaller reads (bzip2, gzip, lz4, snappy, zlib, zstd, ...)
- **Partition datasets** in S3 to query on virtual columns
- **Use larger files** (> 128 MB) to cut overhead

## Costs

- Pay-as-you-go: **$5 per TB scanned**
  - **Successful or cancelled** queries are billed, **failed** ones aren't
  - DDL (CREATE, ALTER, DROP, ...) is free
- Columnar formats (ORC, Parquet) save 30-90% and run faster
- Good partitioning also helps (less query CPU)
- Glue and S3 bill separately

## Federated Query

- Query data anywhere (S3 or on-premises) through Data Source Connectors running on **Lambda**

## Security

- Access control: IAM, ACLs, S3 bucket policies, `AmazonAthenaFullAccess`
- Encrypt .... ???
- Cross-account access possible via S3 bucket policy
- TLS encrypts traffic between Athena and S3

## Anti-Pattern

- Polished reports / visualization => use **QuickSight**
- ETL => use **Glue**
