# QuickSight

- Data visualization service
- **Data sources**
  - Redshift
  - Aurora / RDS
  - Athena
  - EC2-hosted databases
  - Files (S3 or on-premises)
    - Excel
    - CSV, TSV
    - Common or extended log format
- **Data preparation:** limited ETL (e.g. drop some columns from an Excel file)

- **SPICE** (Super-fast, Parallel, In-memory Calculation Engine)
  - Data sets are imported into SPICE
  - Columnar storage, in-memory, machine code generation
  - Speeds up interactive queries on large datasets
  - 10 GB of SPICE per user
  - Highly available / durable
  - Scales to hundreds of thousands of users
