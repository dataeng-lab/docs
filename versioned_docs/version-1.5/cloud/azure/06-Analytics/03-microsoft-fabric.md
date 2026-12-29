# Microsoft Fabric

Microsoft Fabric is a SaaS analytics platform that puts data integration, data engineering, warehousing, real-time analytics, data science and Power BI on one shared lake, **OneLake**. You buy capacity, not individual services. It's where Microsoft now puts most of its analytics investment, and the path it recommends from Synapse.

## OneLake

- One logical data lake per tenant, created automatically. Think "OneDrive for data".
- Tables are stored as **Delta Parquet**, so every Fabric engine (Spark, SQL, KQL, Power BI) reads the same copy.
- Exposes the **ADLS Gen2 APIs**, so existing tools and SDKs can read and write it.
- **Shortcuts** point to data elsewhere (ADLS Gen2, Amazon S3, Google Cloud Storage, Dataverse, other OneLake locations) without copying it.

## Workloads

- **Data Factory:** pipelines (the ADF successor), **Dataflow Gen2** (Power Query, low code), **copy jobs** for simple bulk and incremental copies. See [Azure Data Factory](./00-data-factory.md).
- **Data Engineering:** **lakehouses**, Spark notebooks, Spark job definitions, environments for libraries.
- **Data Warehouse:** a T-SQL warehouse that stores its tables as Delta in OneLake, with full DML and multi-table transactions.
- **Real-Time Intelligence:** **eventstreams** (ingest and route events from Event Hubs, Kafka, CDC sources), **Eventhouses** with KQL databases for fast queries over time series and logs, **Activator** to trigger actions on conditions, real-time dashboards.
- **Data Science:** notebooks, MLflow experiments and models.
- **Databases:** SQL database in Fabric (OLTP based on Azure SQL), and **mirroring**, which keeps a near-real-time Delta replica of Azure SQL, Cosmos DB, Snowflake, PostgreSQL, Databricks Unity Catalog and other sources in OneLake.
- **Power BI:** reports and semantic models. **Direct Lake** mode reads Delta tables in OneLake directly, without importing and without DirectQuery round trips.

## Lakehouse or warehouse

| | Lakehouse | Warehouse |
|---|---|---|
| Main engine | Spark (Python, Scala, Spark SQL) | T-SQL |
| Writes | Spark, pipelines, Dataflow Gen2 | T-SQL, pipelines, Dataflow Gen2 |
| SQL access | Read-only SQL analytics endpoint created automatically | Full read/write T-SQL, multi-table transactions |
| Data | Tables (Delta) plus unstructured files | Tables only |
| Suits | Data engineers working in code, medallion layers | SQL developers, classic dimensional warehouse |

Many teams use both: lakehouses for bronze and silver layers, a warehouse or lakehouse for gold.

## Workspaces and capacities

- **Workspaces** hold **items** (lakehouse, notebook, pipeline, report...). Access is given per workspace with roles (Admin, Member, Contributor, Viewer) and per item.
- A workspace is assigned to a **capacity**. Capacities are sold as **F SKUs** (F2, F4 ... F2048); the number is the count of **capacity units (CU)**.
- All workloads share the capacity. Fabric **smooths** usage over time (background jobs over 24 hours), so short bursts above the SKU are allowed. Sustained overuse leads to **throttling**: interactive delays first, then rejections.
- Pay-as-you-go capacities can be **paused** to stop compute billing. Reservations are cheaper for steady use. A free trial capacity exists.
- OneLake storage is billed separately per GB.

## Governance and DevOps

- Sensitivity labels, lineage and endorsement inside Fabric. Microsoft Purview scans and catalogs Fabric items. See [Microsoft Purview](./07-purview.md).
- **OneLake security** defines folder, table, row and column permissions that apply across engines.
- **Git integration** (Azure DevOps or GitHub) for workspace items, and **deployment pipelines** to promote content from dev to test to production.

## Fabric, Databricks or Synapse

| Choose | When |
|---|---|
| Fabric | You want one SaaS platform with Power BI at the centre, mixed skills (SQL, low code, Spark), and capacity-based pricing |
| Azure Databricks | Heavy data engineering, streaming or ML in code, fine control over compute, multi-cloud, or an existing Databricks estate |
| Synapse | Only for existing workloads; plan their move |

Fabric and Databricks also work together: mirroring a Unity Catalog into Fabric, or using shortcuts to Databricks-written Delta tables, lets Power BI use Direct Lake on top of Databricks pipelines.

## Gotchas

- One capacity is shared by everything in its workspaces. A heavy Spark job can slow Power BI reports. Separate production and development capacities.
- Some features reach Fabric in preview first; check general availability before relying on them in production.
- Private networking works differently from PaaS services (workspace-level private links and managed private endpoints). Check it early if you have strict network requirements.
