---
title: Consumers
---

# Kafka Consumers

A **consumer** reads records from Kafka topics. Unlike a traditional queue, Kafka doesn't push messages or
delete them once delivered. Consumers **pull** records, and each consumer keeps track of how far it has read.

## A minimal consumer

```python
from confluent_kafka import Consumer

consumer = Consumer({
    "bootstrap.servers": "broker1:9092",
    "group.id": "billing-service",
    "auto.offset.reset": "earliest",
    "enable.auto.commit": False,
})
consumer.subscribe(["orders"])

try:
    while True:
        msg = consumer.poll(timeout=1.0)
        if msg is None:
            continue
        if msg.error():
            print(msg.error())
            continue
        process(msg.value())
        consumer.commit(message=msg)   # record progress after processing
finally:
    consumer.close()
```

## Consumer groups

Consumers that share the same `group.id` form a **consumer group**. Kafka divides the topic's partitions among
the group's members, so that **each partition is read by exactly one consumer in the group**.

```text
Topic with 4 partitions, group of 2 consumers:
  consumer A ← partitions 0, 1
  consumer B ← partitions 2, 3
```

This gives you two things:

- **Scaling**: to read faster, add consumers to the group, up to the number of partitions. Any extra consumers
  stay idle, because one partition can't be shared within a group.
- **Independent readers**: different groups each get the full stream. The `billing` group and the
  `analytics` group both read every record, without affecting each other.

## Rebalancing

When group membership changes, partitions are **reassigned**. This is called a **rebalance**. It happens when:

- a consumer joins the group,
- a consumer leaves, crashes or stops calling `poll()` for too long,
- partitions are added to a subscribed topic.

One broker acts as the **group coordinator** for each group. It tracks members through heartbeats. If a
consumer doesn't call `poll()` within `max.poll.interval.ms` (5 minutes by default), it is considered stuck
and removed from the group. This also catches a **livelock**: a consumer that hasn't crashed but isn't making
progress.

Rebalances pause consumption on the affected partitions, so frequent rebalances hurt. To reduce them:

- Keep the processing of each batch shorter than `max.poll.interval.ms`, or lower `max.poll.records`.
- Call `close()` on shutdown, so the group rebalances immediately instead of waiting for a timeout.
- Use the **cooperative** assignment strategy, or the newer consumer protocol (`group.protocol=consumer`,
  generally available since Kafka 4.0). Both move only the partitions that need to move, instead of stopping
  the whole group.

## Offsets and commits

A consumer **commits** the offset of the next record it wants to read, per partition. Kafka stores these
commits in an internal topic called `__consumer_offsets`. After a restart or a rebalance, the consumer that
takes over a partition resumes from the last committed offset.

Kafka doesn't track individual acknowledgments like many JMS queues do. It only stores one position per
partition, which is what keeps it cheap.

| Commit style | How | Trade-off |
|---|---|---|
| **Automatic** | `enable.auto.commit=true` (default). Commits every 5 s during `poll()`. | Simple. Can commit records that weren't processed yet, or re-process records after a crash. |
| **Synchronous** | `commitSync()` | Blocks until the broker confirms, and retries on recoverable errors. Safe but slower. |
| **Asynchronous** | `commitAsync()` | Doesn't wait and doesn't retry, because a retry could overwrite a newer commit. Fast. |

A common pattern: use `commitAsync()` in the main loop for speed, and one final `commitSync()` before closing.

**When** you commit decides your guarantee:

- **Commit after processing** → *at least once*. A crash between processing and commit means the records are
  processed again. Make processing idempotent (for example, upsert by key) to tolerate this.
- **Commit before processing** → *at most once*. A crash after the commit means those records are skipped.

## Where to start reading: `auto.offset.reset`

Used only when the group has **no committed offset** for a partition (a new group, or offsets that expired):

- `latest` (default): start with records written from now on.
- `earliest`: start from the oldest record still kept.
- `none`: throw an error.

## `subscribe()` vs `assign()`

- `subscribe(topics)`: use consumer groups. Kafka assigns partitions and rebalances automatically. This is the
  normal choice.
- `assign(partitions)`: pick specific partitions yourself. No group management and no rebalancing, which is
  useful for tools or replaying a single partition.

A consumer can't use both at the same time.

## Delivery semantics

| Guarantee | Meaning | How |
|---|---|---|
| **At most once** | Never processed twice, but records can be lost | Commit before processing |
| **At least once** | Never lost, but may be processed twice | Commit after processing (the usual choice) |
| **Exactly once** | Each record affects the result once | Kafka transactions + `isolation.level=read_committed`, when output goes to Kafka; or idempotent writes to the external system |

`isolation.level=read_committed` makes the consumer skip records from aborted transactions and wait for open
transactions to finish. The default, `read_uncommitted`, returns everything. See
[Producers](./02-producers.md#transactions).

## Threading

The Java `KafkaConsumer` is **not thread-safe**. Use one consumer per thread. To process faster, either run
more consumers in the group, or have a single consumer hand records to a worker pool and commit carefully once
the workers have finished.

## Consumer lag

**Lag** is the difference between the latest offset in a partition and the group's committed offset: how far
behind the consumer is. It is the main health metric for consumers. See
[Operations](./10-operations.md#monitoring).

```bash
kafka-consumer-groups.sh --bootstrap-server broker1:9092 --describe --group billing-service
```
