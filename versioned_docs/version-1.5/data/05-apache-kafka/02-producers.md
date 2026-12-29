---
title: Producers
---

# Kafka Producers

A **producer** is a client that writes records to Kafka topics. Sending a record looks simple, but the
producer settings decide how fast you write and, more importantly, **whether you can lose or duplicate
data**.

## A minimal producer

```python
from confluent_kafka import Producer

producer = Producer({
    "bootstrap.servers": "broker1:9092,broker2:9092",
    "acks": "all",
    "enable.idempotence": True,
})

def on_delivery(err, msg):
    if err:
        print(f"Delivery failed: {err}")
    else:
        print(f"Written to {msg.topic()} partition {msg.partition()} offset {msg.offset()}")

producer.produce("orders", key="order-123", value='{"amount": 42}', callback=on_delivery)
producer.flush()   # wait until all buffered records are sent
```

`produce()` doesn't send immediately. It puts the record in a local buffer, and a background thread sends
batches to the brokers. The callback tells you whether each record was actually written.

The Java `KafkaProducer` is **thread-safe**: one instance can, and usually should, be shared by all threads of
an application.

## How a record is sent

1. **Serialize** the key and value to bytes (JSON, Avro, Protobuf...).
2. **Choose a partition**: hash of the key if there is one, otherwise spread across partitions.
3. **Add to a batch** for that partition, in memory.
4. **Send the batch** to the partition's leader broker.
5. The broker writes it and **acknowledges** it, or returns an error that may be retried.

## Acknowledgments (`acks`)

`acks` controls when the producer considers a write successful. It is the most important durability setting.

| `acks` | The leader replies when... | Risk |
|---|---|---|
| `0` | Never. The producer doesn't wait. | Data can be lost silently. Fastest. |
| `1` | The leader has written the record. | Lost if the leader dies before followers copy it. |
| `all` (or `-1`) | All **in-sync replicas** have the record. | Safest. Default since Kafka 3.0. |

`acks=all` works together with the topic setting `min.insync.replicas`. With replication factor 3 and
`min.insync.replicas=2`, a write succeeds only if at least 2 replicas have it. If too few replicas are
available, the broker rejects the write instead of accepting data it cannot protect. See
[Internals](./04-internals.md#in-sync-replicas-isr).

## Retries and ordering

Network glitches and leader changes happen. The producer retries failed sends automatically (`retries` is
effectively unlimited by default, bounded by `delivery.timeout.ms`, 2 minutes by default).

Retries create two risks:

- **Duplicates**: the broker wrote the batch, but the acknowledgment was lost. The producer sends it again.
- **Reordering**: batch 1 fails, batch 2 succeeds, then batch 1 succeeds on retry.

`max.in.flight.requests.per.connection` (default 5) is the number of batches a producer can send to a broker
without waiting for replies. Higher means more throughput, but without idempotence it allows reordering on
retry.

## Idempotent producer

**Idempotence** solves both problems. With `enable.idempotence=true` (the default since Kafka 3.0), each
producer gets an ID and numbers its batches. The broker remembers the last sequence number per partition and
**discards duplicates** and **rejects out-of-order batches**.

Result: each record is written **exactly once per partition, in order**, even with retries and up to 5
in-flight requests. It requires `acks=all`. There is almost no reason to turn it off.

## Transactions

Idempotence protects a single partition. **Transactions** let a producer write to **several partitions and
topics atomically**: either all the writes become visible, or none do.

```java
producer.initTransactions();
try {
    producer.beginTransaction();
    producer.send(new ProducerRecord<>("payments", key, value));
    producer.send(new ProducerRecord<>("audit-log", key, value));
    producer.commitTransaction();
} catch (KafkaException e) {
    producer.abortTransaction();
}
```

A transactional producer needs a stable `transactional.id`. Consumers only skip aborted data if they set
`isolation.level=read_committed` (see [Consumers](./03-consumers.md#delivery-semantics)). Transactions are the
basis of **exactly-once** processing in "read from Kafka, process, write to Kafka" pipelines, which is what
[Kafka Streams](./05-kafka-streams.md#processing-guarantees) uses.

## Batching and compression

Sending records one by one would be slow. The producer groups records per partition into batches:

- `batch.size`: maximum size of a batch in bytes (default 16 KB).
- `linger.ms`: how long to wait for a batch to fill before sending (default 5 ms since Kafka 4.0, 0 before).
- `compression.type`: `none`, `gzip`, `snappy`, `lz4` or `zstd`. Batches are compressed as a whole, stored
  compressed on the broker and decompressed only by consumers.

Raising `linger.ms` to 10–50 ms and enabling `lz4` or `zstd` usually improves throughput a lot, at the cost
of a few milliseconds of latency.

## Partitioner

- **With a key**: `hash(key) % number_of_partitions`. Same key, same partition, as long as the partition
  count doesn't change.
- **Without a key**: the default "sticky" partitioner fills a batch for one partition, then moves to another.
  This produces larger batches than pure round-robin.

You can write a custom partitioner, but it is rarely needed. A good key is usually enough.

## Delivery semantics

| Guarantee | Meaning | How to get it |
|---|---|---|
| **At most once** | Never duplicated, but may be lost | `acks=0` or no retries |
| **At least once** | Never lost, but may be duplicated | `acks=all` + retries, without idempotence |
| **Exactly once** | Neither lost nor duplicated | Idempotence, plus transactions across partitions |

## Recommended baseline

```properties
acks=all
enable.idempotence=true
compression.type=lz4
linger.ms=20
# on the topic: replication.factor=3, min.insync.replicas=2
```
