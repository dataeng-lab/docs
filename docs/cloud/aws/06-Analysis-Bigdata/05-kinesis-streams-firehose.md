# Kinesis Data Streams and Firehose

- [1. Kinesis Streams](#1-kinesis-streams)
  - [Kinesis Streams Shards](#kinesis-streams-shards)
  - [Limits](#limits)
- [2. Kinesis Data Firehose (KDF)](#2-kinesis-data-firehose-kdf)
- [3. Kinesis Data Streams vs Firehose](#3-kinesis-data-streams-vs-firehose)

## 1. Kinesis Streams

**Goal:** low-latency streaming ingest at scale

- Streams are split into ordered shards (partitions)
- Data can be reprocessed / replayed
- Multiple applications can consume the same stream
- Real-time processing with scalable throughput
- Data is immutable: once in Kinesis, it can't be deleted

### Kinesis Streams Shards

- A stream has one or more shards
- Billed per provisioned shard; no limit on shard count
- Batch or per-message calls
- Shard count can change over time (reshard, merge)
- **Records are ordered per shard, not globally**

![Kinesis record](./screenshots/kinesis_record.png)

### Limits

- **Producer**
  - 1 MB/s or 1000 messages/s write PER SHARD
  - Otherwise **ProvisionedThroughputException**
- **Consumer**
  - 2 MB/s read PER SHARD across all consumers
  - 5 API calls per second PER SHARD across all consumers
- **Consumer Enhanced Fan-Out**
  - 2 MB/s read PER SHARD, PER ENHANCED CONSUMER
  - No API calls needed (push model)
- **Data Retention**
  - 24 hours by default
  - Can be extended to 7 days

## 2. Kinesis Data Firehose (KDF)

- **Goal:** load data into S3, Redshift, Elasticsearch (ELK) and Splunk
- Fully managed, no administration, automatic scaling
- ***Near real time***: 60 seconds minimum latency for non-full batches
- Supports many data formats
- Converts JSON to Parquet / ORC (S3 only)
- Transforms data with Lambda (e.g. CSV => JSON)
- Compression when the target is **S3**: GZIP, ZIP, SNAPPY
  - Only GZIP if the data is then loaded into Redshift
- Pay for the data going through Firehose
- Spark / KCL can't read from KDF
- **Write to KDF**
  - SDK
  - Kinesis Producer Library (KPL)
  - Kinesis Agent
  - Kinesis Data Streams (KDS)
  - CloudWatch Logs & Events
  - IoT rules action

![Kinesis Data Firehose read and write](./screenshots/kdf_read_write.PNG)

- **Firehose Buffer Size**
  - Firehose accumulates records in a buffer, flushed on time and size rules
  - **Buffer Size (ex: 32 MB):** flushed when reached
  - **Buffer Time (ex: 2 minutes):** flushed when reached
  - Firehose can grow the buffer size automatically to raise throughput
  - High throughput: Buffer Size is hit, so it usually flushes on size
  - Low throughput: Buffer Time is hit, so it usually flushes on time

## 3. Kinesis Data Streams vs Firehose

- **Streams**
  - Write custom code (producer / consumer)
  - Real time (~200 ms latency classic, ~70 ms with enhanced fan-out)
  - You manage scaling (shard splitting / merging)
  - Stores data 1 to 7 days; replay; multiple consumers
  - Pair with **Lambda** to push data into Elasticsearch in real time (for example)
- **Firehose**
  - Fully managed; delivers to S3, Splunk, Redshift, Elasticsearch
  - Serverless transformations with Lambda
  - Near real time **(lowest buffer time is 1 minute)**
  - Automatic scaling
  - No data storage

- Install Kinesis Agent:

```bash
sudo yum install -y aws-kinesis-agent
```
