# Cosmos DB

Azure Cosmos DB is a fully managed, globally distributed NoSQL database with single-digit millisecond latency and automatic scaling. Use it for applications that need fast reads and writes at any scale, users in several regions, or flexible JSON data: user profiles, catalogs, IoT telemetry, gaming, personalization. You pay for throughput (request units) and storage.

## APIs

One service, several wire protocols. You choose the API when you create the account.

| API | Data model | Choose it when |
|---|---|---|
| **NoSQL** (native) | JSON documents, SQL-like query language | New applications. Gets new features first |
| **MongoDB** | BSON documents | Existing MongoDB apps. Two flavours: RU-based, and vCore-based (cluster sizing like MongoDB Atlas) |
| **Apache Cassandra** | Wide-column | Existing Cassandra apps (CQL) |
| **Apache Gremlin** | Graph | Graph traversals of moderate size |
| **Table** | Key-value | Upgrading from Azure Table Storage |
| **PostgreSQL** | Distributed relational (Citus) | Scale-out PostgreSQL. Being folded into Azure Database for PostgreSQL elastic clusters |

## Resource model

- **Account → database → container → item.**
- A container is the unit of scale and holds items (documents, rows, nodes). Throughput can be set on a container or shared at database level.
- Every item has an `id` and a value for the container's **partition key**.

## Partitioning

- Items with the same partition key value form a **logical partition**, limited to **20 GB**. Logical partitions are spread over physical partitions automatically.
- Choose a partition key with **high cardinality** that spreads both storage and requests evenly, and that appears in most queries (`userId`, `tenantId`, `deviceId`). A low-cardinality key (status, country) creates hot partitions and hits the 20 GB limit.
- Queries that filter on the partition key go to one partition. Queries without it fan out to every partition and cost more RUs.
- **Hierarchical partition keys** (up to three levels, for example `tenantId` then `userId`) avoid the 20 GB limit for big tenants while keeping queries targeted.
- The partition key can't be changed after creation; changing it means copying to a new container.

## Request units (RUs)

- Every operation costs RUs, a single currency for CPU, memory and I/O. A point read of a 1 KB item by `id` and partition key costs **1 RU**. Writes, larger items, more indexed properties and cross-partition queries cost more.
- The SDK returns the RU charge of every request. Check it while designing queries.
- Exceeding the provisioned throughput returns HTTP **429** (rate limited); the SDKs retry automatically.

## Capacity modes

| Mode | How it works | Best for |
|---|---|---|
| **Provisioned (manual)** | Fixed RU/s, billed hourly | Steady, predictable traffic |
| **Autoscale** | Scales between 10% and 100% of a max RU/s; billed for the highest level reached each hour | Variable traffic with a known peak |
| **Serverless** | Pay per RU consumed, no provisioning | Dev/test, spiky or low traffic |

## Global distribution

- Add or remove regions at any time; data replicates automatically.
- **Single-region writes** with read regions, or **multi-region writes** where every region accepts writes. Conflicts in multi-write are resolved with last-writer-wins by default, or a custom policy.
- Service-managed failover moves the write region if a region goes down.
- SLA: up to **99.999%** availability for accounts with multiple regions.

## Consistency levels

Five levels, from strongest to weakest. Stronger means more predictable reads but higher latency and lower availability across regions.

| Level | What a reader sees | Typical use |
|---|---|---|
| **Strong** | Always the latest committed write (linearizable) | Financial balances; limited with multi-region writes |
| **Bounded staleness** | Reads lag writes by at most K versions or T seconds | Global apps that can tolerate a known, bounded delay |
| **Session** (default) | Your own writes, in order, within your session; others may lag | Most apps: a user always sees their own changes |
| **Consistent prefix** | Never out of order, but possibly behind | Feeds, timelines |
| **Eventual** | Eventually converges; order not guaranteed | Counters, likes, non-critical data |

Set a default on the account; a request can only ask for a *weaker* level than the default.

## Other features

- **Indexing:** every property is indexed automatically by default. Exclude paths you never filter on to cut write RUs and storage. Composite indexes help `ORDER BY` on several fields.
- **Change feed:** an ordered log of inserts and updates per partition. Used to trigger Azure Functions, build materialized views, or stream changes to analytics. Deletes appear only if you use soft deletes or the "all versions and deletes" mode.
- **TTL:** items expire automatically after a set number of seconds, at no RU cost.
- **Transactions:** stored procedures and transactional batches give ACID transactions within one logical partition.
- **Analytics:** mirroring into Microsoft Fabric (OneLake) gives near real-time analytical copies without consuming RUs. The older analytical store with Synapse Link still exists, but Microsoft now points new projects to Fabric mirroring. See [Microsoft Fabric](../06-Analytics/03-microsoft-fabric.md).
- **Vector search** on the NoSQL API (and MongoDB vCore) for AI and retrieval-augmented generation scenarios.
- **Integrated cache:** a dedicated gateway caches point reads and queries, which cuts RU cost for read-heavy apps.
- **Backups:** periodic (default) or **continuous** with point-in-time restore over 7 or 30 days.
- **Security:** encryption at rest always on (optional customer-managed keys), Entra ID with data-plane RBAC (prefer it to account keys), private endpoints.

## When not to use it

- Relational data with joins across entities, ad-hoc reporting or complex transactions across partitions: use [Azure SQL](./00-azure-sql.md) or [PostgreSQL](./02-open-source-databases.md).
- Large analytical scans over the whole dataset: mirror to Fabric or export to the lake.
- Tiny, low-traffic workloads where Table Storage or a small SQL database is cheaper.
- Unknown access patterns: Cosmos DB rewards designing the partition key and queries up front.
