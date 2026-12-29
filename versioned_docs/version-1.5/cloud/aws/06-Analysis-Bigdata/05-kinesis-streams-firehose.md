# Kinesis Data Streams and Firehose

Kinesis Data Streams is a log you read from; Firehose is a pipe that writes to a destination. They are often used together: Data Streams for real-time consumers, Firehose to land the same data in S3. See [Kinesis and streaming services](./04-Kinesis.md) for the overview.

## Kinesis Data Streams

### Shards, keys and ordering

- A stream is split into **shards**. Each shard is an ordered sequence of records.
- Each record has a **partition key**, a **data blob** (the payload, up to 1 MB) and a **sequence number** assigned by Kinesis.
- Kinesis hashes the partition key (MD5) to choose the shard. Same key, same shard, so **order is guaranteed per key (per shard), not across the stream**.
- Pick a key with many distinct values (user ID, device ID). A low-cardinality key creates a hot shard that throttles while others sit idle.
- Records can't be deleted or changed. They expire at the end of the retention period.

### Capacity modes

| | On-demand | Provisioned |
|---|---|---|
| Shards | Managed by AWS | You set the count and reshard |
| Billing | Per GB written and read, plus a per-stream hourly charge | Per shard-hour, plus PUT payload units |
| Fits | Unknown or spiky traffic | Predictable traffic, lowest cost at steady load |

### Limits per shard

- **Write:** 1 MB/s or 1,000 records/s. Above that, writes fail with `ProvisionedThroughputExceededException`.
- **Read (shared throughput):** 2 MB/s per shard, shared by all consumers, and 5 `GetRecords` calls per second.
- **Read (enhanced fan-out):** each registered consumer gets its own 2 MB/s per shard, pushed over HTTP/2 (`SubscribeToShard`). Latency is around 70 ms instead of about 200 ms or more. Costs extra.

Rule of thumb: use shared throughput for one or two consumers, enhanced fan-out for more, or when latency matters.

### Retention

- 24 hours by default, extendable up to 365 days (paid per GB-month beyond 24 hours, higher rate beyond 7 days).
- Any consumer can re-read from any point inside the window: by sequence number, timestamp, `TRIM_HORIZON` (oldest) or `LATEST`.

### Producers

- **AWS SDK:** `PutRecord` or `PutRecords` (batch up to 500 records). Batch whenever you can.
- **Kinesis Producer Library (KPL):** batching, retries and record aggregation (packs many small records into one, to get past the 1,000 records/s limit). Adds some latency.
- **Kinesis Agent:** a Java daemon that tails log files and sends lines to Kinesis.
- Others: CloudWatch Logs subscriptions, IoT Core rules, DMS, DynamoDB (Kinesis streaming destination).

### Consumers

- **Kinesis Client Library (KCL):** handles shard discovery, load balancing across workers and checkpointing. It uses a DynamoDB table to store leases and checkpoints. One worker can process several shards; one shard is processed by one worker at a time.
- **Lambda:** event source mapping that polls the stream and invokes your function with batches. Set batch size, parallelization factor and on-failure destinations.
- **Managed Service for Apache Flink**, **Firehose**, Spark Structured Streaming on Glue or EMR.

### Resharding

- **Split** a hot shard into two to add capacity; **merge** two cold adjacent shards to cut cost.
- `UpdateShardCount` does it uniformly across the stream.
- After a split, consumers finish the parent shard before reading the children, so per-key order is preserved (KCL handles this).

### Handling throttling

- Retry with exponential backoff (the SDK and KPL do this).
- Fix the partition key if one shard is hot.
- Add shards, or switch to on-demand mode.

## Amazon Data Firehose

Firehose (called Kinesis Data Firehose until February 2024) takes records in, optionally transforms them, buffers them and writes them in batches to a destination. Fully managed, scales automatically, and keeps no data you can replay.

### Sources

- Direct PUT from apps (SDK, Kinesis Agent).
- A Kinesis data stream or an MSK topic.
- CloudWatch Logs, EventBridge, IoT Core, WAF logs, VPC Flow Logs and other AWS services.

### Destinations

- Amazon S3
- Amazon Redshift (Firehose writes to S3, then runs `COPY`)
- Amazon OpenSearch Service and OpenSearch Serverless
- Apache Iceberg tables (including S3 Tables)
- Snowflake, Splunk, Datadog, and other partners
- Any HTTP endpoint

### Buffering

Firehose flushes a batch when the first of two limits is reached:

- **Buffer size:** 1 to 128 MB.
- **Buffer interval:** 0 to 900 seconds. Zero means it sends data almost immediately; it is no longer at least 60 seconds.

High traffic usually flushes on size, low traffic on time. Larger buffers mean fewer, bigger files in S3, which is better for Athena and Spark.

### Processing on the way

- **Lambda transformation:** clean, enrich or reformat records (e.g. CSV to JSON).
- **Format conversion:** JSON to Parquet or ORC, using a table schema from the Glue Data Catalog.
- **Dynamic partitioning:** build the S3 prefix from fields in the record (e.g. `customer_id=.../dt=.../`).
- **Compression** for S3: GZIP, Snappy, Zip, Hadoop-compatible Snappy.
- **Source record backup:** keep a copy of the raw input in S3.
- Records that fail delivery or transformation go to an error prefix in S3.

### Pricing

Pay per GB ingested, plus extra for format conversion, dynamic partitioning and VPC delivery.

## Data Streams vs Firehose

| | Kinesis Data Streams | Firehose |
|---|---|---|
| Purpose | Stream storage for custom consumers | Delivery to a destination |
| Code | You write producers and consumers | None (optional Lambda transform) |
| Latency | Real-time, ~70–200 ms | Seconds to minutes, depending on buffering |
| Storage and replay | 24 hours to 365 days | None |
| Consumers | Many | One destination per Firehose stream |
| Scaling | On-demand mode, or manual shards | Automatic |
