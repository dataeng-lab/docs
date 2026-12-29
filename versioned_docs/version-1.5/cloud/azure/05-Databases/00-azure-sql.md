# Azure SQL

Azure SQL is the family of SQL Server offerings on Azure, all running the same SQL Server engine. The choice is how much of the server you want to manage: a full VM, a managed instance that behaves like a whole server, or a single managed database. Pick it for relational, transactional workloads (OLTP) and for moving existing SQL Server applications.

## Deployment options

| | SQL Server on Azure VM | Azure SQL Managed Instance | Azure SQL Database |
|---|---|---|---|
| Model | IaaS | PaaS | PaaS |
| You manage | OS, SQL Server, patching (with help from the SQL IaaS extension), backups, HA | Databases, schema, security | Databases, schema, security |
| Compatibility | 100% SQL Server, any version | Near 100%: SQL Agent, cross-database queries, CLR, Database Mail, linked servers | Single database scope; no SQL Agent, no cross-database queries (use elastic jobs, elastic query) |
| Networking | In your VNet | Injected into a dedicated subnet of your VNet | Public endpoint with firewall, or private endpoint |
| Choose it when | You need OS access, a specific version, or third-party software on the server | Lift and shift of existing SQL Server apps with minimal changes | New cloud applications, SaaS, anything that fits in one database |

**Elastic pools** (SQL Database) let many databases share one pool of compute. Useful for SaaS with one database per tenant, where each database is busy at different times.

## Purchasing models

- **vCore** (recommended): choose the number of vCores, memory follows the hardware generation, storage billed separately. You can use Azure Hybrid Benefit with existing SQL Server licenses and reserved capacity for discounts.
- **DTU**: a bundled measure of CPU, memory and I/O in fixed sizes (Basic, Standard, Premium). Simple but less flexible. SQL Database only.

## Service tiers (vCore)

| Tier | Architecture | For |
|---|---|---|
| **General Purpose** | Compute separate from remote premium storage | Most business workloads, balanced cost |
| **Business Critical** | Local SSD, Always On availability group with several replicas; one free readable secondary | Low-latency, high-transaction apps; fastest failover |
| **Hyperscale** | Distributed storage with page servers, fast scale, up to 128 TB; up to several named replicas | Large databases, fast backups and restores regardless of size |

- **Serverless** (SQL Database, General Purpose and Hyperscale): compute scales automatically between a min and max vCore setting, billed per second. General Purpose serverless can **auto-pause** after inactivity, so you only pay for storage. Good for dev/test and intermittent apps; the first connection after a pause has a delay.

## Availability and disaster recovery

- High availability is built in: the service fails over to a replica automatically. **Zone redundancy** spreads replicas across availability zones.
- **Active geo-replication** (SQL Database): up to four readable secondaries in other regions, failover per database.
- **Failover groups** (SQL Database and Managed Instance): replicate a group of databases to another region with a listener endpoint that stays the same after failover, so connection strings don't change. Usually the better choice for application DR.
- **Backups** are automatic: full, differential and log backups, with **point-in-time restore** within 1 to 35 days (7 by default). **Long-term retention** keeps weekly, monthly or yearly backups for up to 10 years. Backups can be geo-redundant.

## Security

- **Authentication:** Microsoft Entra ID (users, groups, managed identities) or SQL logins. Prefer Entra; you can make it Entra-only.
- **Network:** server firewall rules, private endpoints, and turning off public access.
- **Encryption:** TDE (transparent data encryption) is on by default for new databases, with service-managed or customer-managed keys. TLS in transit.
- **Always Encrypted:** columns encrypted on the client; the database never sees plaintext or keys.
- **Dynamic data masking:** hides sensitive values from non-privileged users in query results.
- **Row-level security:** filters rows per user with a predicate function.
- **Auditing** to Log Analytics, Event Hubs or storage, and **Microsoft Defender for SQL** for vulnerability assessment and threat detection. See [Defender and Sentinel](../01-Identity-Security/03-defender-sentinel.md).
- **Ledger** tables provide a tamper-evident history of changes.

## Loading and integration

- T-SQL, `bcp`, `BULK INSERT` and `OPENROWSET` from Blob Storage.
- [Data Factory](../06-Analytics/00-data-factory.md) pipelines and change data capture.
- Fabric mirroring replicates Azure SQL Database into OneLake for analytics without ETL. See [Microsoft Fabric](../06-Analytics/03-microsoft-fabric.md).
- Microsoft also offers a SQL database inside Fabric, built on the same engine, aimed at Fabric-centric teams.

:::note
Azure SQL Edge, a small SQL engine for IoT devices, was retired on September 30, 2025.
:::

## Gotchas

- DTU and vCore sizes aren't directly comparable. Measure before migrating.
- Moving to Managed Instance takes planning: it needs its own subnet, and creating or scaling an instance can take a while.
- Serverless auto-pause and resume adds latency to the first query and doesn't suit apps with constant background traffic.
- Long-running queries in one database can't be fixed by adding read replicas unless the app sends reads to the replica (`ApplicationIntent=ReadOnly`).
