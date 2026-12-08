# Relational Database Service (RDS)

RDS runs a relational database engine for you. AWS handles provisioning, patching, backups, failover and storage scaling. You still choose the instance size, design the schema and tune queries. Use it when you want a standard SQL database without running the servers yourself.

Engines: **MySQL, PostgreSQL, MariaDB, Oracle, SQL Server and Db2**. Aurora is a separate, AWS-built engine: see [Aurora](./01-Aurora.md).

## What you manage vs what AWS manages

| AWS | You |
|---|---|
| Hardware, OS, engine installation and patching (in your maintenance window) | Instance class and storage type |
| Automated backups and point-in-time restore | Schema, indexes, queries, parameter groups |
| Multi-AZ failover | Security groups, IAM, encryption choices |
| Storage autoscaling (if enabled) | Scaling compute (resize the instance) |

No SSH or OS access, except on RDS Custom.

## High availability: Multi-AZ

| | Multi-AZ DB instance | Multi-AZ DB cluster |
|---|---|---|
| Standbys | 1, in another AZ | 2, in two other AZs |
| Replication | Synchronous | Semi-synchronous |
| Standbys readable? | No, they only take over on failure | Yes, through a reader endpoint |
| Failover time | Usually 1–2 minutes | Usually under 35 seconds |
| Engines | All | MySQL and PostgreSQL |

- Failover is automatic (AZ outage, instance failure, OS patching). The DNS endpoint moves to the new primary, so apps reconnect to the same name.
- You can convert a single-AZ instance to Multi-AZ without downtime (RDS takes a snapshot and restores it as the standby).
- Multi-AZ is for availability, not read scaling (except the cluster flavour).

## Read replicas

- Asynchronous copies used to scale reads (reports, analytics, read-heavy APIs). Reads can be slightly stale.
- Up to **15** replicas for MySQL, MariaDB and PostgreSQL; **5** for Oracle and SQL Server.
- Same AZ, cross-AZ or cross-Region. Each replica has its own endpoint, so the app must send reads there itself.
- A replica can be promoted to a standalone database (manual DR, or splitting a database off).
- Requires automated backups on the source.
- Replication inside a Region is free; cross-Region replication pays for data transfer.
- A replica can itself be Multi-AZ.

## Storage

- Types: General Purpose SSD (gp2, gp3) and Provisioned IOPS SSD (io1, io2) for I/O-heavy workloads. Magnetic is legacy.
- **Storage autoscaling** grows storage when free space runs low. You set a maximum threshold. It triggers when:
  - free space is below 10% of allocated storage,
  - the low-storage condition has lasted at least 5 minutes,
  - at least 6 hours have passed since the last storage change.
- Storage can grow but never shrink.

## Backups and restore

- **Automated backups:** daily snapshot plus transaction logs, giving point-in-time restore (to within about 5 minutes) over the retention period. Retention is 0–35 days; 0 disables them. The console default is 7 days.
- **Manual snapshots:** taken when you want, kept until you delete them, even after the database is deleted.
- Backup storage is free up to the size of your provisioned storage in the Region; beyond that you pay per GB.
- A restore always creates a **new** DB instance with a new endpoint.
- You can copy snapshots across Regions and share them with other accounts.
- Backups can briefly increase latency on single-AZ instances; on Multi-AZ they're taken from the standby.

## Security

- **Network:** put databases in private subnets and allow access only from the app's security group.
- **Encryption at rest** with KMS. It must be chosen **at creation**. Snapshots, automated backups and read replicas of an encrypted instance are encrypted too; an unencrypted primary can't have encrypted replicas.
- To encrypt an existing database: snapshot it, copy the snapshot with encryption on, restore from the copy, then switch the app over.
- **In transit:** TLS is supported on all engines. Use the AWS root certificate bundle on the client, and enforce TLS with a parameter (for example `rds.force_ssl` on PostgreSQL).
- **IAM database authentication** (MySQL, MariaDB, PostgreSQL): connect with a short-lived token instead of a password.
- **Secrets Manager** can store and rotate the master password (RDS manages it for you if you choose that option).
- Audit and engine logs can be published to CloudWatch Logs.

## Scaling

- **Vertical:** change the instance class. Causes a short outage (or a failover on Multi-AZ).
- **Storage:** grow it manually or with autoscaling.
- **Reads:** add read replicas.
- **Connections:** add RDS Proxy.
- For unpredictable or spiky load, consider Aurora Serverless v2.

## RDS Proxy

- A managed connection pooler between your app and the database. It keeps a pool of database connections and shares them across many client connections.
- Main use: Lambda or other apps that open and close lots of short connections, which would otherwise exhaust the database.
- Cuts failover time (it keeps client connections open and reconnects to the new primary).
- Can require IAM authentication from clients and read database credentials from Secrets Manager.
- Works with MySQL, PostgreSQL, MariaDB, SQL Server and Aurora. Serverless, Multi-AZ, only reachable from inside the VPC.

## Blue/Green deployments

- Creates a staging copy (green) of your production database (blue), kept in sync by replication.
- Test major version upgrades, schema changes or parameter changes on green, then switch over. Switchover usually takes about a minute and keeps the same endpoints.

## RDS Custom

- RDS with access to the underlying OS and database, for apps that need custom patches, agents or settings.
- Pause automation before changing the OS, and take a snapshot first.

:::note
RDS Custom for Oracle is in sunset: AWS announced it on March 31, 2026, and support ends on **March 31, 2027**. RDS Custom for SQL Server is still available. Move Oracle workloads to standard RDS for Oracle or to Oracle on EC2.
:::

## Monitoring

- CloudWatch metrics for CPU, memory, storage, IOPS, connections and replica lag.
- **Enhanced Monitoring:** OS-level metrics every 1–60 seconds.
- **CloudWatch Database Insights** (which absorbed Performance Insights): shows database load and the top SQL statements and wait events behind it.

## Gotchas

- Encryption can't be switched on later without a snapshot-and-restore.
- Restores create new endpoints; update your connection strings or use a DNS name you control.
- Maintenance windows can restart the instance. Pick a quiet slot.
- A stopped RDS instance starts again automatically after 7 days.
