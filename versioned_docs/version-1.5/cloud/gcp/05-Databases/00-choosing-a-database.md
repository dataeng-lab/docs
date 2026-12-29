# Choosing a Database

Google Cloud has one managed option for each common data shape. The choice mostly comes down to three questions: is the data relational, how big does it get (and does it need to scale writes horizontally), and is the workload transactional or analytical?

## Options at a glance

| Service | Data model | Scale | Consistency | Typical use |
|---|---|---|---|---|
| **Cloud SQL** | Relational (MySQL, PostgreSQL, SQL Server) | Vertical; storage up to 64 TB | Strong | Web apps, existing applications, lift-and-shift |
| **AlloyDB** | Relational (PostgreSQL-compatible) | Vertical writes, scale-out reads | Strong | Demanding PostgreSQL workloads, mixed transactional and analytical queries |
| **Spanner** | Relational (GoogleSQL or PostgreSQL dialect) | Horizontal, to petabytes | Strong, global (external consistency) | Global OLTP, financial ledgers, inventory, gaming |
| **Firestore** | Document | Horizontal, serverless | Strong | Mobile and web backends, user profiles, catalogs |
| **Bigtable** | Wide-column key-value | Horizontal, to petabytes | Strong in a single cluster, eventual across replicated clusters | Time series, IoT, ad tech, very high read/write throughput |
| **Memorystore** | In-memory key-value (Redis, Valkey, Memcached) | Memory-bound | Depends on engine | Caches, sessions, leaderboards |
| **BigQuery** | Columnar analytical tables | Serverless, petabytes | Strong | Analytics, BI, data warehouse. See [BigQuery](../06-Analytics/00-bigquery.md) |
| **Cloud Storage** | Objects | Unlimited | Strong | Files, data lake, unstructured data. See [Cloud Storage](../02-Storage/00-cloud-storage.md) |

## How to decide

1. **Analytics over large datasets** (scans, aggregations, BI)? BigQuery. If you also need single-row reads and writes in milliseconds at very high throughput, put those in Bigtable and analyze in BigQuery.
2. **Files, images, logs or raw data?** Cloud Storage.
3. **Relational with transactions?**
   - Fits on one machine and you want standard MySQL/PostgreSQL/SQL Server: **Cloud SQL**.
   - PostgreSQL with heavier load or analytical queries on live data: **AlloyDB**.
   - Needs horizontal write scaling, multi-region writes or 99.999% availability: **Spanner**.
4. **Documents, a flexible schema, or mobile clients with offline sync?** Firestore.
5. **Huge volumes keyed by a single row key** (sensor readings, events, features)? Bigtable.
6. **Sub-millisecond reads of hot data** in front of another database? Memorystore.

## Spanner vs traditional databases

| | Spanner | Traditional relational | Traditional NoSQL |
|---|---|---|---|
| Schema | Yes | Yes | Usually no |
| SQL | Yes | Yes | Limited or none |
| Consistency | Strong | Strong | Often eventual |
| Availability | High, automatic failover | Failover to a standby | High |
| Scaling | Horizontal | Vertical | Horizontal |
| Replication | Automatic | Configured by you | Configured by you |

## Gotchas

- Don't pick Spanner or Bigtable for small workloads: both have a minimum cost and reward careful key design.
- Bigtable has no SQL joins and no multi-row transactions. Firestore has limited querying (no joins, constrained filters).
- Moving between engines later is a migration project. Decide on access patterns first.
