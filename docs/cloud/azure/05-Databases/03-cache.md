# Caching with Redis

A cache keeps frequently read data in memory so the application doesn't hit the database every time. On Azure the managed option is Redis: Azure Managed Redis for new work, and the older Azure Cache for Redis, which is being retired.

:::note
**Azure Cache for Redis is being retired.**

- Enterprise and Enterprise Flash tiers retire on March 31, 2027. New Enterprise caches can't be created from April 1, 2026.
- Basic, Standard and Premium tiers retire on September 30, 2028.

The replacement is **Azure Managed Redis**. Migration mostly means a new host name and access settings in the client.
:::

## Azure Managed Redis

- Built on Redis Enterprise software, run by Microsoft.
- Includes Redis modules such as RediSearch (including vector search), RedisJSON, RedisBloom and RedisTimeSeries.
- Tiers balance memory and compute differently (memory-optimized, balanced, compute-optimized), plus a flash-optimized tier that keeps less-used data on NVMe to lower cost for large caches.
- High availability with replicas across availability zones; **active geo-replication** for multi-region, multi-write caches.
- Clustering is built in, so the cache scales out across shards.

## Azure Cache for Redis (legacy)

| Tier | What you get |
|---|---|
| Basic | Single node, no SLA. Dev/test only |
| Standard | Primary and replica, SLA |
| Premium | Clustering, persistence, VNet injection, geo-replication |
| Enterprise / Enterprise Flash | Redis Enterprise with modules and active geo-replication |

Existing caches keep working until their tier's retirement date. Plan the move to Managed Redis.

## Caching patterns

- **Cache-aside (lazy loading):** the app reads from the cache; on a miss it reads the database and writes the result to the cache. Simple, and the cache only holds data that's actually requested. The first read is slow and data can be stale until it expires.
- **Write-through:** the app writes to the database and the cache at the same time. Reads are always fresh, but you cache data that may never be read.
- **TTL on every key:** caps how stale data can be and stops the cache filling with unused keys. Add a little random jitter so many keys don't expire at once.
- **Session store:** keep web session state in Redis so any app instance can serve any user.
- **Other uses:** rate limiting, leaderboards (sorted sets), distributed locks, pub/sub, queues.

## Connecting securely

- TLS only. Non-TLS ports are off by default.
- Use **Microsoft Entra ID** authentication with managed identities instead of access keys where the client library supports it.
- Private endpoints to keep the cache off the public internet.
- Reuse connections: create one client (connection multiplexer) per process, not per request.

## When to use something else

- Reads from Cosmos DB only: the Cosmos DB **integrated cache** can be enough and needs no extra service. See [Cosmos DB](./01-cosmos-db.md).
- Data that must never be lost: Redis can persist data, but treat it as a cache unless the tier and configuration guarantee durability; keep the source of truth in a database.
