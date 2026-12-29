# PostgreSQL and MySQL

Azure runs PostgreSQL and MySQL as managed services: Azure handles patching, backups, high availability and monitoring, and you keep the community engine and its tools. Choose them when your application or team already uses one of these engines, or when you want an open-source relational database instead of SQL Server.

:::note
Retired options you may still see in older notes:

- **Single Server** for MySQL and for PostgreSQL has been retired. Flexible Server is the only deployment model.
- **Azure Database for MariaDB** was retired on September 19, 2025. Microsoft's migration path is Azure Database for MySQL Flexible Server.
:::

## Flexible Server basics

Both engines use the same Flexible Server model:

| Compute tier | For |
|---|---|
| **Burstable** | Dev/test and small apps with low average CPU |
| **General Purpose** | Most production workloads |
| **Memory Optimized** (Business Critical for MySQL) | Memory-heavy and high-concurrency workloads |

- **Stop and start** a server to stop paying for compute when it's not used (storage is still billed). It restarts automatically after a few days if left stopped.
- **Storage** grows with optional auto-grow; IOPS can be scaled, depending on the storage type.
- **Maintenance windows** let you choose when patches are applied.
- **Reserved capacity** for one or three years lowers the price for steady workloads.

## High availability

- **Zone-redundant HA:** a standby in another availability zone with synchronous replication; automatic failover. The production default where zones exist.
- **Same-zone HA:** standby in the same zone, for regions without zones or lower latency.
- **Read replicas:** asynchronous copies in the same or another region to offload reads or for regional DR. They can be promoted to standalone servers.

## Backups

- Automatic, with point-in-time restore within **1 to 35 days** (7 by default).
- Choose geo-redundant backup storage at creation to allow restoring into the paired region.

## Networking and security

- **Private access (VNet integration):** the server sits in a delegated subnet of your VNet and has no public endpoint.
- **Public access:** reachable over the internet, protected by firewall rules; add **private endpoints** for private connectivity.
- TLS enforced by default.
- **Microsoft Entra authentication** alongside native database users; managed identities let apps connect without passwords.
- Data encrypted at rest; customer-managed keys supported.

## PostgreSQL specifics

- Supports many extensions, including **pgvector** for vector search, PostGIS, `pg_cron`, `pg_stat_statements` and `azure_storage` for loading from Blob Storage. Extensions must be allow-listed in server parameters first.
- **PgBouncer** is built in for connection pooling.
- **Elastic clusters** distribute tables across several nodes (based on the Citus extension) for scale-out PostgreSQL.
- Major version upgrades can be done in place.

## MySQL specifics

- **Data-in replication** syncs from an external MySQL server, useful for migrations.
- Slow query logs and audit logs can be sent to Log Analytics.
- Supports MySQL 8.x versions; older versions move to extended support when the community stops supporting them.

## Migrating in

- **Azure Database Migration Service** for online (minimal downtime) or offline migrations.
- Native tools: `pg_dump` / `pg_restore`, `mysqldump`, `mydumper`, logical replication.

## Gotchas

- `SUPERUSER` (PostgreSQL) and `SUPER` (MySQL) privileges aren't available on a managed service. Extensions and settings that need them may not work.
- Read replicas lag behind the primary. Don't send reads that must see the latest write to a replica.
- A stopped server restarts by itself after the maximum stop period, so don't rely on stopping for long-term savings.
