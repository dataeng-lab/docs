# Kinesis and streaming services

"Kinesis" covers several streaming services that are often confused. This page says what each one does and which to pick. [Kinesis Data Streams and Firehose](./05-kinesis-streams-firehose.md) goes into detail on the two you'll use most.

## The services

- **Kinesis Data Streams (KDS):** a durable, ordered log split into shards. Producers write, and any number of consumers read and can replay. You write the consumer code. Real-time (under a second).
- **Amazon Data Firehose** (called Kinesis Data Firehose until February 2024): a delivery pipe. It buffers incoming records and writes them to S3, Redshift, OpenSearch, Splunk, Snowflake, Iceberg tables or HTTP endpoints. No code and no storage: data goes straight through.
- **Amazon Managed Service for Apache Flink** (formerly Kinesis Data Analytics): runs Apache Flink applications for stateful stream processing (windows, joins, aggregations). Write them in Java, Scala, Python or SQL; Studio notebooks let you run Flink SQL interactively.
- **Kinesis Video Streams:** ingests video and audio from devices. See [Media services](../13-media.md).

:::note
Kinesis Data Analytics for SQL applications has been discontinued. You couldn't create new applications after October 15, 2025, and AWS deleted the remaining ones from January 27, 2026. The replacement is Managed Service for Apache Flink, with Flink SQL in Studio notebooks.
:::

## Which one?

| Need | Use |
|---|---|
| Land a stream in S3, Redshift or OpenSearch with no code | Firehose |
| Several independent consumers, replay, custom low-latency processing | Kinesis Data Streams |
| Windowed aggregations, joins, stateful logic on streams | Managed Service for Apache Flink |
| Kafka APIs and ecosystem (Connect, Kafka clients) | [MSK](./06-MSK.md) |
| Simple decoupling between services, one consumer per message | [SQS](../07-Application-Integration-Messaging/00-SQS.md) |

## A typical pipeline

```text
Apps / devices
   -> Kinesis Data Streams        (buffer, ordering, replay)
        -> Managed Flink          (real-time aggregates, alerts)
        -> Lambda                 (per-event reactions)
        -> Firehose -> S3 (Parquet, partitioned) -> Glue Catalog -> Athena
```

If you only need the S3 branch, skip KDS and write to Firehose directly.

## Common uses

- Clickstream and application events into a data lake.
- Log and metrics ingestion for search and dashboards.
- Real-time metrics, anomaly detection and alerting with Flink.
- Change data capture: DynamoDB Streams, or DMS writing changes to Kinesis.

## Security

- IAM controls who can write to and read from each stream or delivery stream.
- Encryption at rest with KMS; TLS in transit.
- VPC interface endpoints keep traffic off the internet.
