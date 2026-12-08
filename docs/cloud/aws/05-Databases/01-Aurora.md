# Aurora

Aurora is AWS's own relational database engine, compatible with **MySQL** and **PostgreSQL**. Your existing drivers and SQL work unchanged. Unlike RDS, the storage layer is distributed and shared by all instances in the cluster. That makes replicas cheap, failover fast, and storage self-managing. It costs a bit more than RDS for the same instance size, and is usually the default choice for new MySQL or PostgreSQL workloads on AWS.

## Storage

- A cluster volume shared by the writer and all readers. It grows automatically, in 10 GiB steps, up to **256 TiB** on supported engine versions (the limit was 128 TiB before July 2025). You pay only for what you use, and it shrinks when data is deleted.
- **6 copies** of the data across **3 AZs** (2 per AZ).
- Quorum: a write needs 4 of 6 copies, a read needs 3 of 6. Aurora can lose an entire AZ and still write, or an AZ plus one more copy and still read.
- Storage repairs itself: damaged segments are rebuilt from the other copies in the background.
- **Pricing:** Aurora Standard charges per I/O request; **Aurora I/O-Optimized** has no I/O charges but higher instance and storage prices. Switch to I/O-Optimized when I/O makes up more than about a quarter of your Aurora bill.

## Cluster and replicas

- One **writer** instance and up to **15 Aurora Replicas** (readers). Replicas read the same storage, so replica lag is usually well under 100 ms.
- If the writer fails, Aurora promotes a replica, usually in about 30 seconds. You can set failover priority tiers. With no replicas, Aurora creates a new writer, which takes longer.
- **Replica auto scaling** adds or removes readers based on CPU or connections.

## Endpoints

| Endpoint | Points to |
|---|---|
| Cluster (writer) endpoint | The current writer. Use for writes. |
| Reader endpoint | Load-balances connections across the readers. |
| Custom endpoint | A subset of instances you choose, for example larger readers for analytics. |
| Instance endpoint | One specific instance. Mostly for troubleshooting. |

The reader endpoint balances **connections**, not queries. A long-lived connection pool sticks to the readers it first connected to.

## Backups and recovery

- Continuous backup to S3 with point-in-time restore. Retention is **1–35 days** (you can't turn backups off).
- Manual snapshots are kept until you delete them.
- **Backtrack** (Aurora MySQL only): rewinds the cluster in place to an earlier point, up to 72 hours back, without restoring from a backup.
- **Cloning:** creates a new cluster that shares the original's storage using copy-on-write. Fast and cheap for test copies of production.

## Aurora Serverless v2

- Capacity is measured in Aurora Capacity Units (ACUs) and scales up and down in fine steps within the range you set, in seconds.
- Can scale down to **0 ACUs** and pause when idle, then resume on the next connection (takes a few seconds).
- You can mix serverless and provisioned instances in one cluster.
- Good for variable, spiky or unpredictable workloads, dev and test environments, and multi-tenant SaaS.

## Aurora Global Database

- One primary Region (read/write) and up to 10 secondary Regions (read-only), replicated at the storage layer.
- Typical replication lag under 1 second.
- Up to 16 read replicas per secondary Region.
- On a Regional outage, you can promote a secondary in about a minute (RTO around 1 minute, RPO typically about 1 second).
- **Write forwarding** lets apps in a secondary Region send writes, which are forwarded to the primary.
- Simpler alternative for basic DR: cross-Region read replicas (Aurora MySQL), but Global Database is recommended.

:::note
Aurora Multi-Master (several writers in one Region) was retired and is no longer offered. For active-active writes across Regions, look at Aurora DSQL.
:::

## Other features

- **Parallel Query** (Aurora MySQL): pushes filtering and aggregation down to the storage layer, spreading one analytical query across thousands of storage nodes.
- **Zero-ETL integration with Redshift:** Aurora data shows up in Redshift within seconds, without building pipelines.
- **Database Activity Streams:** near-real-time stream of database activity, for auditing.
- **Machine learning integration:** call SageMaker or Bedrock from SQL.
- Same security model as RDS: VPC, security groups, KMS encryption at creation, TLS, IAM authentication, Secrets Manager.

## Aurora DSQL

A separate, serverless, distributed SQL database that is PostgreSQL-compatible. There are no instances to size. It scales reads, writes and storage on its own, and can run **active-active across Regions**, with strong consistency in every Region. It supports a subset of PostgreSQL features (for example, no foreign keys at the time of writing), so check compatibility before migrating. Use it for apps that need multi-Region writes and very high availability.

## When to choose Aurora over RDS

- You need fast failover, many read replicas or cross-Region DR.
- Storage size is hard to predict.
- The workload is spiky (Serverless v2).
- Stick with RDS when cost matters most for a small, steady workload, or when you need an engine Aurora doesn't support (Oracle, SQL Server, Db2, MariaDB).
