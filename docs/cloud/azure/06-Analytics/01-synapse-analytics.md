# Azure Synapse Analytics

Synapse Analytics is a workspace that brings together a data warehouse (dedicated SQL pools), on-demand SQL over the lake (serverless SQL pool), Apache Spark pools and ADF-style pipelines. It was Azure's main analytics platform before Microsoft Fabric. You still meet it in many existing platforms.

:::note
Synapse is still supported and Microsoft has not announced a retirement. But Microsoft now steers new analytics work to [Microsoft Fabric](./03-microsoft-fabric.md) and offers migration assistants for Synapse dedicated SQL pools and Spark. For a new platform, look at Fabric or Databricks first.
:::

## Workspace components

- **Dedicated SQL pool** (formerly SQL Data Warehouse): provisioned MPP data warehouse.
- **Serverless SQL pool:** always available, pay-per-query SQL over files in the lake.
- **Apache Spark pools:** managed Spark clusters for notebooks and Spark job definitions.
- **Pipelines and data flows:** the same engine as [Data Factory](./00-data-factory.md).
- **Linked services:** connections to storage, databases and other services.
- Every workspace has a primary [ADLS Gen2](../02-Storage/02-data-lake-gen2.md) account.

## Dedicated SQL pool

- **MPP architecture:** a control node receives the query, builds a distributed plan and sends work to compute nodes. Data is always split into **60 distributions**, spread across the compute nodes. The Data Movement Service shuffles rows between nodes when a join or aggregation needs it.
- Sized in **DWUs** (Data Warehouse Units, from DW100c upward). Scaling changes the number of compute nodes.
- You can **pause** the pool to stop compute billing; storage is still billed.

### Distribution types

| Type | How rows are placed | Use for |
|---|---|---|
| Hash | By a hash of one column | Large fact tables (more than about 2 GB). Pick a column with many distinct values, used in joins, and not skewed |
| Round-robin | Evenly, at random | Staging tables and tables with no good hash key. Fast to load, but joins need data movement |
| Replicated | A full copy on each compute node | Small dimension tables (under about 2 GB) joined often |

Data movement is the usual cause of slow queries. Check the query plan for shuffle and broadcast moves.

### Indexes and loading

- **Clustered columnstore index** is the default and the right choice for large tables. Rowgroups compress best with about 1 million rows each, so load in large batches.
- **Heap** tables load fastest; use them for staging.
- Clustered and nonclustered rowstore indexes exist for point lookups.
- Load with **`COPY INTO`** (recommended). PolyBase external tables also work but take more setup.
- Use result set caching and materialized views for repeated dashboard queries. Workload management (workload groups, classifiers) isolates loads from user queries.

## Serverless SQL pool

- No infrastructure: you query files in the lake with T-SQL and pay **per TB of data processed**.
- Reads Parquet, Delta, CSV and JSON. Partition elimination works on folder paths and Delta partitions.
- Good for exploring the lake, creating logical views for Power BI, and light transformation with CETAS (`CREATE EXTERNAL TABLE AS SELECT`).
- Not a warehouse: no DML on files, and no caching of data between queries.

```sql
SELECT country, COUNT(*) AS orders
FROM OPENROWSET(
    BULK 'https://mylake.dfs.core.windows.net/sales/orders/year=2026/*.parquet',
    FORMAT = 'PARQUET'
) AS rows
GROUP BY country;
```

- For repeated access, create an **external data source**, an **external file format** and **external tables**, or views over `OPENROWSET`.
- Use Parquet or Delta instead of CSV to cut the data processed and the bill.

## Spark pools

- Managed Spark with autoscale and auto-pause. Notebooks (Python, Scala, SQL, .NET), Spark job definitions (JAR or Python files) and pipelines can run them.
- Tables created in Spark appear in the shared lake database, so serverless SQL can query them.
- Startup takes a few minutes for a cold pool.

## Synapse Link

Near-real-time replication of operational data into the analytics side without ETL, for Azure Cosmos DB and Azure SQL / SQL Server. For new work, Fabric **mirroring** covers the same need and is where Microsoft is investing.

## Security

- Authentication with [Microsoft Entra ID](../01-Identity-Security/00-entra-id.md) (recommended) or SQL authentication. MFA through Entra.
- Workspace roles (Synapse RBAC) plus SQL permissions inside pools.
- **Column-level** and **row-level security**, **dynamic data masking**, transparent data encryption.
- **Managed virtual network** and private endpoints; data exfiltration protection limits outbound traffic to approved tenants.

## When not to use it

- New platforms where Fabric or Databricks fits: they get the new features.
- Small, simple workloads: Azure SQL Database or serverless SQL alone is cheaper than a dedicated pool.
- Highly concurrent, low-latency queries: a dedicated pool has concurrency limits per DWU level.
