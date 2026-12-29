# Spanner

Spanner is a relational database that scales horizontally like NoSQL while keeping SQL, schemas and strongly consistent ACID transactions, even across regions. Use it when a relational workload outgrows one machine, needs multi-region writes, or needs very high availability: payments, ledgers, inventory, gaming backends.

## How it works

- Data is split into ranges (**splits**) by primary key and spread across servers. Spanner moves and splits ranges automatically as load and size change.
- Each split is replicated with Paxos across zones (regional) or regions (multi-region).
- **TrueTime** (GPS and atomic clocks with bounded uncertainty) gives every transaction a global timestamp. That's how Spanner provides **external consistency**: transactions appear in the same order everywhere, in real time.
- Availability SLA: **99.99%** for regional instances, **99.999%** for multi-region.

## Compute capacity

- Capacity is set in **nodes** or **processing units** (1 node = 1,000 PUs). Small instances start at 100 PUs.
- More capacity means more throughput and more storage per instance. Scale up or down online, manually or with autoscaling.
- Instance configuration (regional, dual-region or multi-region) decides where replicas live and is set at creation.

## Schema design

### Primary keys and hotspots

Rows are stored in key order, so keys that increase monotonically send every new write to the same split. That split becomes a **hotspot** and caps throughput.

- Avoid sequential IDs and timestamps as the first key column.
- Use a **UUIDv4**, a hash of the natural key, or a **bit-reversed sequence**.
- If you need time order, put another column first (for example `customer_id, event_time`), or store the timestamp descending only when queries need the newest first.

### Interleaved tables

- An **interleaved** child table is stored physically with its parent row: `Orders` interleaved in `Customers` keeps a customer's orders next to the customer.
- The child's primary key starts with the parent's key. Joins between parent and children are local and fast.
- Use it for strong parent-child relationships that are usually read together.

### Secondary indexes

- Speed up lookups on non-key columns. Adding one to an existing table runs in the background without locking the table.
- Use `STORING` columns to answer queries from the index alone.
- Indexes on monotonically increasing columns create hotspots too.

## Features

- Two SQL dialects: **GoogleSQL** and **PostgreSQL**, chosen per database.
- **Change streams** capture inserts, updates and deletes for replication to BigQuery, Pub/Sub or Dataflow.
- **Spanner Graph** for graph queries (GQL) over the same data, plus **full-text** and **vector search**.
- Point-in-time recovery (up to 7 days), backups, and database-level CMEK.
- **Data Boost** runs analytical queries and exports on separate compute without affecting the transactional workload; BigQuery can query Spanner through federation.

## IAM

Grant at project, instance or database level. Common roles:

- `roles/spanner.admin`: full control of instances and databases.
- `roles/spanner.databaseAdmin`: create, alter and drop databases, and grant access to them.
- `roles/spanner.databaseUser`: read and write data, run DDL changes allowed by fine-grained access.
- `roles/spanner.databaseReader`: read data and schema.
- `roles/spanner.viewer`: see instances and databases, but not the data.

Fine-grained access control can restrict users to specific tables and columns.

## Spanner, Cloud SQL or AlloyDB?

| | Spanner | Cloud SQL | AlloyDB |
|---|---|---|---|
| Write scaling | Horizontal | Vertical | Vertical |
| Multi-region writes | Yes | No | No |
| Availability | Up to 99.999% | 99.95%–99.99% depending on edition | 99.99% |
| Compatibility | Its own engine (GoogleSQL or PostgreSQL dialect) | Native MySQL, PostgreSQL, SQL Server | PostgreSQL |
| Fits | Global or very large OLTP | Standard application databases | Demanding PostgreSQL |

## Gotchas

- Key design matters more than in a single-node database. Bad keys cause hotspots no amount of nodes fixes.
- Not every PostgreSQL feature exists in the PostgreSQL dialect; check before migrating.
- There's a minimum cost per instance; very small apps are cheaper on Cloud SQL.
