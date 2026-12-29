# Choosing a storage service

Start from the shape of the data and how it will be read, not from the service list. Most solutions combine several of the options below, for example a data lake for raw files plus a database for the application.

## By data and access pattern

| You have | And need | Use |
|---|---|---|
| Files of any kind (images, backups, exports) | Cheap, durable storage over HTTPS | [Blob Storage](./01-blob-storage.md) |
| Large analytical datasets (Parquet, Delta, CSV) | Directories, ACLs, Spark and SQL engines on top | [Data Lake Storage Gen2](./02-data-lake-gen2.md) |
| Applications that expect a file system | SMB or NFS shares mounted by many machines | [Azure Files](./03-files-disks.md) |
| A VM's operating system and data | Low-latency block storage | [Managed disks](./03-files-disks.md) |
| Messages between components | Simple, cheap queue | [Queue Storage](./03-files-disks.md); Service Bus for ordering, topics, dead-lettering |
| Simple key-value entities | Very cheap lookups by key | [Table Storage](./03-files-disks.md) |
| JSON documents, high scale, global users | Single-digit millisecond reads and writes, multi-region | [Cosmos DB](../05-Databases/01-cosmos-db.md) |
| Relational data, transactions, SQL | Joins, constraints, ACID | [Azure SQL](../05-Databases/00-azure-sql.md) or [PostgreSQL / MySQL](../05-Databases/02-open-source-databases.md) |
| Data that's read far more than it changes | Fast reads in front of a database | [Cache](../05-Databases/03-cache.md) |
| Warehouse-style analytics | SQL over large, mostly append-only data | [Fabric](../06-Analytics/03-microsoft-fabric.md), [Synapse](../06-Analytics/01-synapse-analytics.md) or [Databricks](../06-Analytics/02-databricks.md) on the lake |

## Questions that settle it

- **Structure:** fixed schema (relational), flexible documents (Cosmos DB), or opaque files (Blob)?
- **Access:** point lookups by key, range queries, full scans, or file-system operations?
- **Latency:** milliseconds (database, cache, Premium SSD) or seconds are fine (Blob, lake)?
- **Consistency and transactions:** do several writes need to succeed or fail together?
- **How long and how often:** hot data, or rarely read archives (use cool, cold and archive tiers)?
- **Who reads it:** applications, analysts with SQL, Spark jobs, or people with mapped drives?
- **Compliance:** retention, immutability (WORM), data residency, customer-managed keys?

## Moving data into Azure storage

| Tool | Use it for |
|---|---|
| **AzCopy** | Command-line copies and syncs, fast and resumable. Scripts and one-off moves |
| **Azure Storage Explorer** | Desktop app to browse, upload and manage blobs, files, queues and tables |
| **Data Factory / Fabric pipelines** | Scheduled or repeatable copies from databases, SaaS and other clouds. See [Data Factory](../06-Analytics/00-data-factory.md) |
| **Azure Storage Mover** | Managed migration of on-premises file shares (SMB, NFS) to Azure Files or Blob |
| **Azure File Sync** | Keep Windows file servers in sync with Azure Files |
| **Data Box family** | Offline transfer: Microsoft ships you a device when the network is too slow for the volume |

Rule of thumb for offline transfer: if copying over your link would take longer than a couple of weeks, a physical device is worth considering.
