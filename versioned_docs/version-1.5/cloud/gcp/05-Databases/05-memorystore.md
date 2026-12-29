# Memorystore

Memorystore is managed in-memory data storage: Redis, Valkey or Memcached without running the servers yourself. Put it in front of a database to serve hot data in under a millisecond, or use it for sessions, rate limiting, leaderboards and queues.

## Engines

| Service | Notes |
|---|---|
| **Memorystore for Valkey** | Valkey (the open-source fork of Redis). Cluster mode, scales by shards |
| **Memorystore for Redis Cluster** | Redis in cluster mode, scales out by adding shards |
| **Memorystore for Redis** | Single primary, optional replicas. Simpler, limited to one node's memory |
| **Memorystore for Memcached** | Simple distributed cache, no persistence or replication |

## Tiers (Memorystore for Redis)

- **Basic:** one node, no replication. A failure or maintenance empties the cache. Fine for disposable caches.
- **Standard:** primary plus replica in another zone, with automatic failover. Optional read replicas to scale reads.

Cluster-mode services (Valkey, Redis Cluster) replicate across zones per shard.

## Persistence

- Redis and Valkey can persist with **RDB snapshots** or **AOF** (append-only file), so data survives restarts.
- Treat Memorystore as a cache first. Keep the source of truth in a database.

## Connectivity and security

- Instances have private IPs only, reached from your VPC through Private Service Access or Private Service Connect. See [VPC](../04-Network/00-vpc.md).
- In-transit encryption (TLS) and AUTH or IAM authentication are available; enable them.

## Caching patterns

- **Cache-aside (lazy loading):** read from the cache; on a miss, read the database and write the result to the cache with a TTL. Simple, and the cache only holds data that's actually requested.
- **Write-through:** write to the database and the cache together. Reads are always fresh, but you cache data nobody reads.
- Always set **TTLs**, and plan for the cache being empty (cold start, failover).
