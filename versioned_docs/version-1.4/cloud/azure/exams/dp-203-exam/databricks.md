# Databricks

- Data Science and Engineering
- Machine Learning
- SQL (workloads are only available in premium tier workspaces)

## Delta Lake

It brings the features below to data lakes:

- CRUD
- ACID
- Data versioning and time travel
- Support for batch and streaming data
- Standard formats and interoperability: uses Parquet as format to store data

## Retrieve version

- `versionAsOf`
- `timestampAsOf`

## SQL Warehouses

The data is stored in files that are abstracted by Delta tables in a Hive metastore,
but from the perspective of the user or client application, the SQL Warehouse behaves like a relational database.

- Dashboards: can be scheduled to refresh their data periodically, and notify subscribers by email
  that new data is available.
