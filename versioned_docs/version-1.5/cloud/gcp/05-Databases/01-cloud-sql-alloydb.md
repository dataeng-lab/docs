# Cloud SQL and AlloyDB

Cloud SQL is managed MySQL, PostgreSQL and SQL Server: Google runs the VM, patches, backups and failover, and you get a standard database engine. AlloyDB is Google's PostgreSQL-compatible database built for higher performance and analytical queries on live data. Start with Cloud SQL; move to AlloyDB when PostgreSQL needs more throughput, and to [Spanner](./02-spanner.md) when it needs horizontal write scaling.

## Cloud SQL

### Editions

- **Enterprise:** the standard offering.
- **Enterprise Plus:** higher availability SLA, faster machine types, data cache, near-zero-downtime maintenance, longer PITR retention.

### High availability

- An **HA** (regional) instance has a primary in one zone and a standby in another zone of the same region, with synchronous replication to a regional disk.
- If the primary or its zone fails, Cloud SQL fails over automatically. The IP address stays the same; connections drop and must reconnect.
- The standby can't serve reads. Use read replicas for that.

### Read replicas

- Asynchronous copies for read scaling: in the same region, **cross-region** (also a disaster recovery option you can promote), or replicas of an **external** server.
- Writes always go to the primary, so Cloud SQL scales writes **vertically** only (a bigger machine).

### Backups and recovery

- Automated daily backups, with **7 retained by default** (configurable), plus on-demand backups.
- **Point-in-time recovery** uses the binary logs (MySQL) or write-ahead logs (PostgreSQL) to restore to any second within the retention window. Restores create a new instance.
- Set a **maintenance window** so updates happen at a predictable time.

### Storage

- SSD or HDD. Enable **automatic storage increase**; storage grows up to 64 TB but can't shrink.

### Connectivity and security

- **Private IP** (recommended): the instance gets an address reachable from your VPC through Private Service Access or Private Service Connect.
- **Public IP:** restrict it with authorized networks, and prefer the connectors anyway.
- **Cloud SQL Auth Proxy** and the language **connectors** handle TLS and authorization with IAM, so you don't manage certificates or IP allow lists.
- **IAM database authentication** lets users and service accounts log in with IAM credentials instead of database passwords (MySQL and PostgreSQL).
- Data is encrypted at rest; CMEK is available. See [KMS](../01-Security/01-kms-secrets.md).

### When not to use Cloud SQL

- Write load beyond one large machine, or multi-region writes: Spanner.
- Heavy analytics: export or replicate to BigQuery, or query live data through BigQuery federated queries.

## AlloyDB for PostgreSQL

- **PostgreSQL-compatible**: existing drivers, extensions and tools work.
- **Compute and storage are separated.** Storage is a regional, replicated layer, so replicas don't each copy the data.
- **Read pools** add read-only nodes behind one endpoint for scaling reads.
- **Columnar engine** keeps hot columns in memory in columnar form and speeds up analytical queries on transactional data without a separate warehouse.
- **Vector search** with pgvector and Google's ScaNN index, for AI applications.
- HA primary with automatic failover; continuous backups with PITR.
- **AlloyDB Omni** is the downloadable edition that runs on-premises, on other clouds or in Kubernetes.

### Cloud SQL or AlloyDB?

| | Cloud SQL | AlloyDB |
|---|---|---|
| Engines | MySQL, PostgreSQL, SQL Server | PostgreSQL only |
| Performance | Standard engine performance | Higher transactional throughput, much faster analytical queries |
| Read scaling | Read replicas, each with its own storage | Read pools on shared storage |
| Cost | Lower entry point | Higher; pays off on demanding workloads |
| Pick it when | Standard app database, smaller workloads, MySQL or SQL Server | Large PostgreSQL workloads, mixed OLTP and analytics, AI apps with vectors |

## Database Migration Service

Database Migration Service moves MySQL, PostgreSQL, SQL Server and Oracle databases into Cloud SQL or AlloyDB, with continuous replication to keep downtime short.
