# Caching

## ElastiCache

- Managed Memcached and Redis
- Takes load off databases for read-heavy workloads
- Helps make your application stateless
- **Memcached**
  - Simple database cache, not a database itself
  - No failover or Multi-AZ
  - No backups
  - Multi-node for partitioning data (sharding)
- **Redis**
  - Works as a cache or as a standalone database
  - Read replicas to scale reads and for high availability
  - Failover and Multi-AZ
  - Backups
  - Data durability with AOF persistence
  - Sets and Sorted Sets

### Cache Security

- IAM authentication for Redis
- IAM policies on ElastiCache only cover AWS API-level security
- Redis AUTH
  - Set a "password/token" when creating a Redis cluster
  - Extra security layer on top of security groups
  - SSL in-flight encryption
- Memcached
  - SASL-based authentication (advanced)

## DynamoDB Accelerator (DAX)

- Managed, highly available, in-memory cache for DynamoDB
- Can cut DynamoDB response times from milliseconds to microseconds
- Lives inside the VPC you choose
