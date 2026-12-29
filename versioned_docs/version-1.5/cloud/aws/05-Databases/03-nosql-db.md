# Other Databases

Besides RDS, Aurora and DynamoDB, AWS runs managed versions of several specialised databases. Most are "compatible with" an open-source engine: your existing drivers and queries work, but the engine underneath is AWS's own, so check feature support before migrating.

## DocumentDB

- Document database that is compatible with the **MongoDB** API. Stores JSON-like documents and supports rich queries and indexes on any field.
- Built like Aurora: storage is separate from compute, 6 copies across 3 AZs, up to 15 read replicas. Elastic clusters add sharding for very large workloads.
- Use it when you have MongoDB applications or need flexible documents with more query power than DynamoDB.

## Keyspaces

- Serverless, **Apache Cassandra**-compatible (CQL) wide-column database. No nodes to manage; on-demand or provisioned capacity like DynamoDB.
- Data is replicated across 3 AZs; multi-Region replication is available.
- Use it to move existing Cassandra workloads off self-managed clusters.

## Neptune

- Graph database for highly connected data: social networks, recommendation engines, fraud rings, knowledge graphs, network topology.
- Supports both models: **property graph** (queried with Gremlin or openCypher) and **RDF** (queried with SPARQL).
- Aurora-like storage, up to 15 read replicas, serverless option. **Neptune Analytics** runs graph algorithms in memory.
- Use it when your queries are mostly about relationships ("friends of friends who bought X"), which are slow as joins in SQL.

## MemoryDB

- In-memory database compatible with **Valkey** and **Redis OSS**, with a durable multi-AZ transaction log. Data survives node failures.
- Microsecond reads, single-digit millisecond writes.
- Unlike ElastiCache, it's meant to be the **primary** database, not a cache in front of one.
- Use it for leaderboards, sessions, real-time counters or anything that needs Redis data structures and durability.

## Timestream

- Time-series database for metrics, IoT sensor data and application telemetry.
- **Timestream for InfluxDB:** managed InfluxDB, open-source compatible (InfluxQL, Flux, Telegraf). This is the option to choose for new workloads.

:::note
Timestream for LiveAnalytics (the original serverless Timestream engine) is in maintenance mode: it no longer accepts new customers, and AWS isn't adding features. Use Timestream for InfluxDB for new projects.
:::

## QLDB

:::note
Amazon QLDB (Quantum Ledger Database) reached end of support on **July 31, 2025** and has shut down. AWS's recommended path is Aurora PostgreSQL with an append-only, audited table design.
:::

## Which database?

| Need | Choice |
|---|---|
| Relational, SQL, joins, transactions | RDS or Aurora |
| Key-value at any scale, known access patterns | DynamoDB |
| JSON documents, MongoDB apps | DocumentDB |
| Cassandra workloads | Keyspaces |
| Relationships and graph traversals | Neptune |
| In-memory, durable, Redis data structures | MemoryDB |
| Cache in front of a database | ElastiCache or DAX |
| Time series | Timestream for InfluxDB |
| Full-text search, log analytics | OpenSearch |
| Analytics warehouse | Redshift |
