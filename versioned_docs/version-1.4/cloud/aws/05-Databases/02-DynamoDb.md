# DynamoDB

DynamoDB is a serverless key-value and document database. There are no servers or instances to size: you create a table and read and write items through an API, with single-digit millisecond latency at any scale. It suits workloads with known access patterns and lots of traffic, such as user profiles, shopping carts, sessions, IoT data and gaming state. The trade-off is that you design the table around your queries, not the other way round.

## Data model

- **Table:** a collection of items. There's no "database" level; tables belong to an account and Region.
- **Item:** a row, up to **400 KB** including attribute names.
- **Attributes:** fields. Apart from the key, each item can have different attributes, and you can add new ones at any time.
- Data types:
  - Scalar: String, Number, Binary, Boolean, Null
  - Document: List, Map (nested up to 32 levels)
  - Set: String set, Number set, Binary set

## Primary key

Chosen at table creation and can't be changed.

- **Partition key only:** must be unique per item. Example: `user_id`.
- **Partition key + sort key** (composite): the pair must be unique. Items with the same partition key are stored together, sorted by the sort key. Example: `customer_id` + `order_date`, so you can fetch "all orders of a customer in March" in one query.
- DynamoDB hashes the partition key to place the item on a partition. Pick a **high-cardinality** key (user ID, device ID) so traffic spreads evenly. A low-cardinality key (status, country, today's date) creates **hot partitions** that throttle.

## Reading data

- **GetItem:** one item by full primary key.
- **Query:** items with one partition key, optionally filtered on the sort key (`begins_with`, `between`, comparison operators). Efficient.
- **Scan:** reads the whole table. Slow and expensive; avoid on large tables outside batch jobs (or use parallel scan).
- Filter expressions are applied after reading, so you still pay for the items read.
- Reads are **eventually consistent** by default. **Strongly consistent** reads cost twice as much and aren't available on GSIs.
- **PartiQL** gives a SQL-like syntax over the same operations. It doesn't add joins.

## Capacity modes

| | On-demand | Provisioned |
|---|---|---|
| How you pay | Per request | Per hour for the capacity you set |
| Scaling | Automatic, instant for typical traffic | You set RCU/WCU; add auto scaling to adjust them |
| Best for | New, unpredictable or spiky workloads | Steady, predictable traffic where you want the lowest cost |

You can switch modes, with a limit on how often.

Capacity units:

- **1 RCU** = one strongly consistent read per second, or two eventually consistent reads per second, of an item up to **4 KB**.
- **1 WCU** = one write per second of an item up to **1 KB**.
- Larger items use more units (rounded up). Transactional reads and writes cost **2x**.
- Example: 10 strongly consistent reads/s of 6 KB items = 10 × 2 = 20 RCU. Eventually consistent: 10 RCU.

Partitions are managed for you. **Adaptive capacity** shifts throughput to busy partitions automatically, but it can't fix a badly chosen key. Exceeding capacity returns `ProvisionedThroughputExceededException`; the SDKs retry with backoff.

## Secondary indexes

| | Local secondary index (LSI) | Global secondary index (GSI) |
|---|---|---|
| Key | Same partition key, different sort key | Any partition key and sort key |
| When created | Only at table creation | Any time |
| Limit per table | 5 | 20 (default) |
| Consistency | Eventual or strong | Eventual only |
| Capacity | Shares the table's | Its own (provisioned mode) |
| Size limit | 10 GB per partition key value | None |

- Indexes let you query by attributes other than the primary key. Choose which attributes to **project** into the index (keys only, some, or all).
- If a GSI in provisioned mode is throttled, writes to the base table get throttled too. Give GSIs enough write capacity.

## DynamoDB Streams

- An ordered log of item changes (insert, modify, remove), kept for **24 hours**.
- Choose what each record holds: keys only, new image, old image, or both.
- Typical consumers: Lambda (react to changes, update aggregates, send notifications), replication, or pushing changes to OpenSearch or a data lake.
- Kinesis Data Streams for DynamoDB is an alternative with longer retention and more consumers.

## Other features

- **TTL:** set an expiry timestamp attribute and DynamoDB deletes the item for free, usually within a few days of expiry. Expired items still appear in reads until deleted, so filter on the timestamp if it matters.
- **Transactions:** `TransactWriteItems` and `TransactGetItems` give all-or-nothing operations across up to 100 items and several tables.
- **Conditional writes:** only write if a condition holds, for example optimistic locking on a version attribute.
- **Global tables:** multi-Region, multi-active replication. Write in any Region; changes replicate usually within a second. Conflicts are resolved with "last writer wins" by default; a strong-consistency option across Regions also exists.
- **Backups:** on-demand backups (kept until deleted) and **point-in-time recovery** for any second in the last 1–35 days (configurable). Restores create a new table.
- **Export to S3** (from PITR, no impact on the table) and **import from S3**. **Zero-ETL integrations** replicate tables into Redshift or OpenSearch.
- **Caching:** DAX gives microsecond reads. See [Caching](./04-cache.md).
- **Encryption** at rest is always on (AWS-owned, AWS-managed or customer-managed KMS key). Access is controlled with IAM, down to items and attributes with condition keys.
- **Table classes:** Standard, and Standard-Infrequent Access for tables where storage costs dominate.

## Design tips

- List your access patterns first, then design keys and indexes to serve each one with a `Query` or `GetItem`.
- **Single-table design** stores several entity types in one table with generic keys (`PK`, `SK`) so related items can be fetched in one query. Efficient, but harder to read and change; use it when you know the patterns well.
- Use write sharding (adding a random or calculated suffix to the key) when a single key must take very heavy writes.

## When not to use it

- The app already relies on a relational schema, joins or ad-hoc SQL: use RDS or Aurora.
- Heavy analytics over the whole dataset: export to S3 and use Athena or Redshift.
- Large objects (BLOBs): store them in S3 and keep the metadata and S3 key in DynamoDB.
