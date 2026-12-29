---
title: Choosing Tools
---

# Choosing Tools

**Architecture is strategic. Tools are tactical.** The architecture answers *what* you are building, *why*,
and *when*. Tools are *how* you make it real. Choose the architecture first, then the tools that fit it, not
the other way around.

A common mistake is to start from a trendy tool ("let's use Kafka") and then look for a problem it can solve.
Start from the requirements instead.

## Questions to ask first

Before comparing products, answer these questions about your data and its users:

- **What data will be stored?** Structured tables, JSON events, images, logs? How much, and how fast does it
  grow?
- **How will it be transformed?** Batch jobs once a day, or continuous streaming?
- **Who needs access, and how?** Analysts with SQL, data scientists with Python, applications through an API?
- **What are the access patterns?** Large scans over a few columns, lookups of a single record by key, full
  text search?
- **What are the latency requirements?** Is a report that is one day old fine, or must data be fresh within
  seconds?
- **What skills does the team have?** A tool the team can operate well beats a better tool nobody knows.

## Criteria for choosing a storage system

Storage is usually the hardest choice to reverse, so it deserves the most care. The criteria below help
compare databases and storage engines.

### Data model

How the data is organized:

- **Relational** (tables with a fixed schema): PostgreSQL, MySQL, cloud warehouses.
- **Key-value**: Redis, DynamoDB. Very fast lookups by key, little else.
- **Document**: MongoDB, Couchbase. Flexible JSON-like records.
- **Wide-column**: Cassandra, HBase, Bigtable. Huge tables, fast access by row key.
- **Files in object storage**: Parquet or Iceberg tables on S3, ADLS or GCS. Cheap, scalable, good for
  analytics.

### Storage model

- **In-memory**: very fast, but limited by RAM and data can be lost on restart unless persisted.
- **Persistent**: data is written to disk and survives restarts.

### Consistency model

- **Strong consistency**: a read always sees the latest write.
- **Eventual consistency**: replicas converge over time, and a read may briefly return old data. See
  [the CAP theorem](./01-data-architecture.md#the-cap-theorem).

### Physical model

- **Single machine**: simple, but limited in size and a single point of failure.
- **Distributed**: data is spread over many nodes. Scales further, but is harder to operate.

### Read and write performance

- Is the workload **read-heavy**, **write-heavy**, or balanced?
- Does the system handle **range scans** (all orders from last week) well, or is it built for **random reads**
  of single records?

### Secondary indexes

Can you efficiently query by a column other than the primary key? How well are those indexes supported, and
what do they cost on writes?

### Failure handling

- What happens when a server dies? Does the system keep running?
- How is data replicated and restored when a server is replaced?
- How easy is it to add or remove (decommission) a node?

### Compression

Which compression codecs are supported, and can you choose them per table or column? Good compression cuts
storage costs and speeds up scans.

### Load balancing

How does the system spread load across nodes, especially under high throughput or when one key gets much
more traffic than others (a "hot key")?

### Concurrency

- Does it support **atomic read-modify-write** operations (such as increment a counter, or compare-and-set)?
- How does it handle **locking**? Can concurrent writers block each other or deadlock?

### Security

Does it support authentication, fine-grained authorization (table, row, column), encryption at rest and in
transit, and audit logs? See [Data Governance](../07-data-governance/index.md).

## Build or buy?

For each component, consider:

- **Managed service** (BigQuery, Snowflake, Amazon MSK, Databricks): less operational work, faster to start,
  but higher unit cost and some lock-in.
- **Open source, self-managed** (Spark on Kubernetes, self-hosted Kafka): more control and potentially
  cheaper at scale, but you need people to run it.
- **Custom build**: only when nothing existing fits and the component gives you a real competitive advantage.

A useful rule: buy or use managed services for undifferentiated plumbing, and spend your engineering time on
what makes your data valuable.
