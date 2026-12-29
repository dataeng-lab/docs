# Caching

A cache keeps frequently read data in memory so the app doesn't hit the database every time. It cuts latency, takes load off the database for read-heavy workloads, and can hold session state so app servers stay stateless. The cost is extra complexity: you have to decide how data gets into the cache and how stale it may get.

## ElastiCache

Managed in-memory data stores. Three engines:

| | Valkey / Redis OSS | Memcached |
|---|---|---|
| Data structures | Strings, hashes, lists, sets, sorted sets, streams, geospatial | Strings only |
| Replication and failover | Yes, read replicas and Multi-AZ automatic failover | No |
| Persistence and backups | Snapshots, restore | None, data is lost when a node goes away |
| Sharding | Cluster mode | Client-side across nodes |
| Threads | Mostly single-threaded per shard | Multi-threaded |
| Pub/sub, transactions, Lua | Yes | No |
| Use it for | Most cases: caching, sessions, leaderboards, queues, rate limiting | Simple object cache where losing data is fine |

**Valkey** is the open-source fork of Redis, supported by AWS and priced lower than Redis OSS on ElastiCache. It's the default choice for new clusters.

### Deployment options

- **Serverless:** no nodes to choose. Scales automatically; you pay for data stored and requests. Good default for new or variable workloads.
- **Node-based clusters:** you pick node types and counts.
  - **Cluster mode disabled:** one shard, one primary plus up to 5 replicas. All data must fit in one node.
  - **Cluster mode enabled:** data is split across up to 500 shards, each with its own replicas. Scales writes and memory.

### Security

- Runs in your VPC. Control network access with security groups.
- IAM policies control the ElastiCache **API** (creating and deleting clusters), not who can read data.
- To authenticate clients (Valkey and Redis OSS):
  - **IAM authentication** with short-lived tokens, or
  - **RBAC** users and passwords, or the older single **AUTH** token.
- Encryption in transit (TLS) and at rest (KMS) are both available; serverless caches always have them on.
- Memcached supports SASL authentication.

## Caching strategies

**Lazy loading (cache-aside):** the app reads from the cache; on a miss, it reads from the database and writes the result to the cache.

- Only data that is actually requested gets cached.
- A node failure isn't fatal, just slower.
- The first read of anything is slow (three round trips), and data can be stale until it expires.

**Write-through:** the app writes to the database and updates the cache at the same time.

- Cached data is always fresh.
- Every write is slower, and the cache fills with data that may never be read. Missing data still needs lazy loading as a fallback.

**TTL:** give every key an expiry. It caps staleness and keeps memory in check. Combine it with either strategy above. Add a little random jitter to TTLs so many keys don't expire at once.

**Eviction:** when memory is full, the engine evicts keys according to its policy (for example least recently used). Frequent evictions mean the cache is too small.

Caching works best for data that is read often and changes rarely. Don't cache data that must always be exact (account balances) unless you invalidate it reliably.

## DynamoDB Accelerator (DAX)

- In-memory cache built specifically for DynamoDB. Uses the same API, so apps switch to it by changing the client, with no cache logic to write.
- Cuts read latency from milliseconds to **microseconds**.
- Two caches: an **item cache** (GetItem, BatchGetItem) and a **query cache** (Query, Scan results). Default TTL is 5 minutes.
- Write-through: writes go through DAX to DynamoDB.
- Runs as a cluster in your VPC, Multi-AZ, up to 11 nodes.
- Only eventually consistent reads are cached. Strongly consistent reads go straight to DynamoDB.
- DAX vs ElastiCache: use DAX for plain DynamoDB reads; use ElastiCache to cache computed results (aggregations, rendered pages) or data from other sources.
