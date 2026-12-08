# Azure Event Hubs

Event Hubs is a managed event streaming service for ingesting millions of events per second. Like Kafka, it's a partitioned, append-only log that several consumers read independently. It also exposes a Kafka-compatible endpoint, so many Kafka applications work without code changes. Use it as the front door for telemetry, logs, clickstreams and CDC streams.

## Concepts

- **Namespace:** the management container with its own endpoint (`<name>.servicebus.windows.net`), tier and capacity.
- **Event hub:** a stream inside the namespace (the equivalent of a Kafka topic).
- **Partitions:** an event hub is split into partitions, each an ordered sequence of events. The partition count is set at creation (up to 32 on Standard, more on Premium and Dedicated). On Premium and Dedicated you can increase it later, but not on Standard.
- **Partition key:** events with the same key go to the same partition, so **ordering is guaranteed per partition**, not across the hub. Without a key, events are spread round-robin.
- **Consumer group:** an independent view of the stream with its own read positions. Each downstream application gets its own consumer group.
- **Offset and checkpoint:** consumers track their position per partition. The Event Processor client (or `EventProcessorClient` in the SDKs) stores checkpoints in a blob container and balances partitions across instances.
- Have at most one active reader per partition per consumer group. Up to 5 concurrent readers per partition per consumer group are allowed, but they all receive the same events.

## Tiers

| | Basic | Standard | Premium | Dedicated |
|---|---|---|---|---|
| Capacity unit | Throughput units (TU) | Throughput units (TU) | Processing units (PU) | Capacity units (CU) |
| Retention | 1 day | Up to 7 days | Up to 90 days | Up to 90 days |
| Consumer groups | 1 | 20 | 100 per hub | 1,000 per hub |
| Kafka endpoint | No | Yes | Yes | Yes |
| Capture | No | Yes (extra cost) | Included | Included |
| Isolation | Shared | Shared | Dedicated resources per namespace | Single-tenant cluster |

- One TU gives about **1 MB/s or 1,000 events/s in** and **2 MB/s out**. **Auto-inflate** raises TUs automatically on Standard (it doesn't scale them back down).
- Premium and Dedicated give more predictable latency and higher limits per partition.

## Kafka endpoint

Point Kafka clients at the namespace on port 9093. The event hub name is the topic.

```properties
bootstrap.servers=mynamespace.servicebus.windows.net:9093
security.protocol=SASL_SSL
sasl.mechanism=PLAIN
sasl.jaas.config=org.apache.kafka.common.security.plain.PlainLoginModule required \
  username="$ConnectionString" \
  password="Endpoint=sb://mynamespace.servicebus.windows.net/;SharedAccessKeyName=...;SharedAccessKey=...";
```

- Prefer OAuth with Entra ID (`sasl.mechanism=OAUTHBEARER`) over connection strings in production.
- Not every Kafka feature exists: no Kafka Streams state stores on the broker side or broker-level configuration. Check compatibility for transactions and compaction on your tier.
- See the [Kafka section](../../../data/05-apache-kafka/01-concepts.md) for the underlying concepts.

## Other features

- **Capture:** writes the stream automatically to [ADLS Gen2 or Blob Storage](../02-Storage/02-data-lake-gen2.md) as Avro (or Parquet through the no-code editor) on a time or size window. The cheapest way to land raw events in the lake.
- **Schema Registry:** stores Avro (and JSON) schemas in schema groups for producers and consumers.
- **Stream processing:** Stream Analytics, Fabric eventstreams, Databricks or Functions read from Event Hubs.
- **Geo-disaster recovery:** pairs namespaces and replicates metadata only (not events), with an alias that can fail over. Newer **geo-replication** (Premium and Dedicated) also replicates the data. Check what your tier supports.
- **Availability zones:** supported in regions that have them.

## Security

- Authenticate with [Entra ID and RBAC](../01-Identity-Security/01-rbac.md) roles (Azure Event Hubs Data Sender, Data Receiver, Data Owner) and managed identities. Shared access signature (SAS) keys also work but are harder to rotate and audit; you can disable local auth.
- Private endpoints, IP firewall rules, customer-managed keys for encryption at rest (Premium and Dedicated).

## Event Hubs, IoT Hub or Kafka

| | Event Hubs | IoT Hub | Kafka on HDInsight or self-managed |
|---|---|---|---|
| Direction | Ingest only (device to cloud) | Two-way: cloud-to-device messages, device twins, device identity | Both producers and consumers, any topology |
| Device management | No | Yes, per-device identity and auth | No |
| Ops | Fully managed | Fully managed | You manage brokers, upgrades and scaling |
| Use for | High-volume telemetry, logs, app events | Fleets of IoT devices you need to control | Full Kafka features and ecosystem |

For queues and commands between applications, use Service Bus instead. See [Messaging](../07-Integration/00-messaging.md).

AWS equivalent: [Kinesis Data Streams](../../aws/06-Analysis-Bigdata/05-kinesis-streams-firehose.md), or [MSK](../../aws/06-Analysis-Bigdata/06-MSK.md) for Kafka.
