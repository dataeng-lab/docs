---
title: Operations
---

# Operating Kafka

This page covers the day-to-day tools for running a cluster: the command-line tools, replicating data between
clusters, the REST Proxy and monitoring.

## Command-line tools

The scripts ship in Kafka's `bin/` folder. They all connect with `--bootstrap-server`. The old `--zookeeper`
option no longer exists since Kafka 4.0. On a secured cluster, pass client settings with
`--command-config client.properties`.

### Topics: `kafka-topics.sh`

```bash
# Create
kafka-topics.sh --bootstrap-server broker1:9092 --create \
  --topic orders --partitions 6 --replication-factor 3 \
  --config min.insync.replicas=2 --if-not-exists

# List and describe
kafka-topics.sh --bootstrap-server broker1:9092 --list
kafka-topics.sh --bootstrap-server broker1:9092 --describe --topic orders

# Increase the number of partitions (it can never be decreased)
kafka-topics.sh --bootstrap-server broker1:9092 --alter --topic orders --partitions 12

# Delete (requires delete.topic.enable=true on brokers, which is the default)
kafka-topics.sh --bootstrap-server broker1:9092 --delete --topic orders
```

`--describe` shows the leader, replicas and ISR of each partition. A partition whose ISR is smaller than its
replica list is **under-replicated**.

Remember that adding partitions changes which partition each key goes to, so per-key ordering is broken
for existing keys.

### Topic configuration: `kafka-configs.sh`

```bash
# Override settings for one topic
kafka-configs.sh --bootstrap-server broker1:9092 --alter \
  --entity-type topics --entity-name orders \
  --add-config retention.ms=259200000,cleanup.policy=delete

# Show overrides
kafka-configs.sh --bootstrap-server broker1:9092 --describe \
  --entity-type topics --entity-name orders
```

The same tool manages broker settings (`--entity-type brokers`) and SCRAM users (`--entity-type users`).

### Consumer groups: `kafka-consumer-groups.sh`

```bash
kafka-consumer-groups.sh --bootstrap-server broker1:9092 --list

# Partitions, committed offsets and lag per consumer
kafka-consumer-groups.sh --bootstrap-server broker1:9092 --describe --group billing-service

# Replay: move the group back to the beginning (the group must be stopped)
kafka-consumer-groups.sh --bootstrap-server broker1:9092 --group billing-service \
  --topic orders --reset-offsets --to-earliest --execute
```

Without `--execute`, `--reset-offsets` only shows what it would do, which is useful as a dry run.

### Quick testing

```bash
kafka-console-producer.sh --bootstrap-server broker1:9092 --topic orders \
  --property parse.key=true --property key.separator=:

kafka-console-consumer.sh --bootstrap-server broker1:9092 --topic orders \
  --from-beginning --property print.key=true
```

### Other tools

- `kafka-acls.sh`: manage ACLs. See [Security](./09-security.md#authorization-with-acls).
- `kafka-reassign-partitions.sh`: move partitions between brokers, for example after adding a broker.
- `kafka-leader-election.sh`: trigger a preferred leader election.
- `kafka-metadata-quorum.sh`: check the health of the KRaft controller quorum.

## Replicating between clusters

**Mirroring** means copying topics from one Kafka cluster to another. It is used for:

- **disaster recovery**: a standby cluster in another region,
- **multi-region** setups: data produced locally, available everywhere,
- **aggregation**: several edge clusters feeding a central one,
- **migrations**, for example from on-premises to the cloud.

Kafka's built-in tool is **MirrorMaker 2** (MM2). It runs on Kafka Connect and replicates:

- topic data and topic configurations,
- consumer group offsets, translated to the target cluster, so consumers can fail over,
- ACLs.

By default, a mirrored topic is renamed with the source cluster's alias (`orders` from cluster `paris` becomes
`paris.orders`), which prevents infinite loops in active-active setups.

Cross-cluster replication is harder than replication within a cluster:

- **High latency** between regions, which also means the copy is always a little behind.
- **Limited bandwidth**, so compress the data and replicate only the topics you need.
- **Higher cost**: cloud providers charge for cross-region traffic.

## REST Proxy

The **Confluent REST Proxy** exposes Kafka over HTTP. It lets clients that can't use a Kafka library (scripts,
legacy systems, some serverless platforms) produce and consume messages, view cluster state and perform some
admin operations. It listens on port **8082** by default.

```bash
# List topics (v3 API)
curl -s http://localhost:8082/v3/clusters | jq .
curl -s http://localhost:8082/v3/clusters/<cluster-id>/topics | jq .

# Produce a record
curl -X POST http://localhost:8082/v3/clusters/<cluster-id>/topics/orders/records \
  -H "Content-Type: application/json" \
  -d '{"key": {"type": "STRING", "data": "order-123"}, "value": {"type": "JSON", "data": {"amount": 42}}}'
```

HTTP adds overhead, so native clients are faster for high-volume applications.

## Monitoring

Kafka brokers and clients publish their metrics through **JMX**. A common setup is to expose them to
Prometheus with the **JMX exporter** Java agent and build dashboards in Grafana:

```bash
export KAFKA_OPTS="-javaagent:/opt/jmx-exporter/jmx_prometheus_javaagent.jar=7071:/opt/jmx-exporter/kafka.yml"
kafka-server-start.sh config/server.properties
```

The broker then serves its metrics at `http://broker:7071/metrics` for Prometheus to scrape. `kafka.yml`
defines which JMX beans are exported and how they are named.

### Metrics to watch

| Metric | Healthy value | What a bad value means |
|---|---|---|
| `UnderReplicatedPartitions` | 0 | A follower is behind or a broker is down. Data is less protected. |
| `UnderMinIsrPartitionCount` | 0 | Producers with `acks=all` are being rejected. |
| `OfflinePartitionsCount` | 0 | Some partitions have no leader. They can't be read or written. |
| `ActiveControllerCount` | Exactly 1 across the cluster | No controller (or a split) means metadata changes are stuck. |
| Request latency (`TotalTimeMs` for Produce, Fetch) | Stable | Disk, network or overloaded brokers. |
| Disk usage per `log.dirs` | Well below 100% | A full disk takes the broker down. Check retention. |
| **Consumer lag** | Stable or shrinking | Consumers can't keep up, or are stuck. |

Consumer lag isn't a broker metric. Read it with `kafka-consumer-groups.sh --describe`, or with a dedicated
tool such as Burrow or a lag exporter, and alert when it keeps growing.
