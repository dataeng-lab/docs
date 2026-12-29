---
title: Core Concepts
---

# Kafka Core Concepts

**Apache Kafka** is a distributed **event streaming platform**. Applications write events to it, Kafka stores
them durably, and other applications read them, either right away or much later.

Think of Kafka as a **shared, append-only log** that many systems can write to and read from at their own
pace. A payment service writes "payment accepted" events; a fraud service, a notification service and a data
warehouse loader each read the same events independently, without knowing about each other.

## Why Kafka

Before Kafka, systems were often wired together point to point: every producer called every consumer
directly. With 5 sources and 5 targets, that is up to 25 integrations to build and maintain. Kafka sits in the
middle: each system only needs to talk to Kafka.

Kafka is more than a message queue:

- **Publish/subscribe**: many consumers can read the same data, each at its own speed.
- **Storage**: messages are kept on disk and replicated, for hours, days or forever. Reading a message does
  not delete it, so data can be replayed.
- **Processing**: with [Kafka Streams](./05-kafka-streams.md) and [ksqlDB](./08-ksqldb.md), data can be
  transformed as it flows.

It is also fast: data stays in the same binary format from producer to disk to consumer, so brokers don't
need to re-encode it, and they use **zero-copy** to send bytes from disk to the network (see
[Internals](./04-internals.md)).

## Events (records)

The unit of data in Kafka is an **event**, also called a **record** or **message**. It has:

| Part | Purpose |
|---|---|
| **Key** | Optional. Decides which partition the record goes to, and identifies the entity (e.g. `customer-42`). |
| **Value** | The payload, usually JSON, Avro or Protobuf bytes. |
| **Timestamp** | When the event happened (set by the producer) or when the broker received it. |
| **Headers** | Optional key-value metadata, such as a trace ID. |

By default, a broker accepts records up to about **1 MB**. Kafka is designed for many small events, not for
large files: store big files in object storage and send a reference to them.

## Topics

A **topic** is a named stream of related events, such as `orders` or `page-views`. It is similar to a table in
a database, except that it is append-only: new events are added at the end, and existing events never
change.

## Partitions

Each topic is split into one or more **partitions**. A partition is an ordered, immutable sequence of records
stored on disk.

```text
Topic "orders" with 3 partitions

Partition 0:  [0] [1] [2] [3] [4] [5]  ← new records appended here
Partition 1:  [0] [1] [2] [3]
Partition 2:  [0] [1] [2] [3] [4]
```

Partitions are what make Kafka scale:

- Different partitions can live on **different brokers**, so a topic can hold more data and serve more
  traffic than one machine could.
- Several consumers can read **different partitions in parallel**.

Two rules are important to remember:

- **Order is guaranteed only within a partition**, not across a whole topic.
- **You can add partitions to a topic, but never remove them.** Adding partitions also changes which partition
  a given key maps to, so plan the partition count up front.

## Offsets

Each record in a partition gets a sequential number called its **offset**. Offsets are unique within a
partition and never reused. A consumer tracks its position by remembering the last offset it processed in
each partition (see [Consumers](./03-consumers.md)).

## Keys and partitioning

When a producer sends a record:

- **With a key**: Kafka hashes the key to pick the partition. All records with the same key always go to the
  same partition, so **events for the same entity stay in order**. For example, all events for `order-123`
  (created, paid, shipped) are read in that order.
- **Without a key**: records are spread across partitions to balance the load.

Choose keys carefully. If one key is far more frequent than others (a "hot key"), its partition gets most of
the traffic.

## Brokers and clusters

A **broker** is a Kafka server. A **cluster** is a group of brokers working together. Each broker stores some
of the partitions, receives records from producers, assigns offsets, writes them to disk and serves them to
consumers.

Clients only need the address of one or a few brokers (the **bootstrap servers**). From there, they discover
the whole cluster: which brokers exist and which one leads each partition.

Each partition is **replicated** on several brokers (usually 3). One replica is the **leader** and handles
reads and writes; the others are **followers** that copy it and can take over if the leader fails. Cluster
metadata is managed by **controllers** using the **KRaft** protocol. Both are covered in
[Internals](./04-internals.md).

:::note ZooKeeper
Older Kafka versions relied on Apache ZooKeeper to store cluster metadata. KRaft replaced it, and
**Kafka 4.0 removed ZooKeeper support entirely**. You will still see `--zookeeper` in old tutorials. Ignore it.
:::

## Retention

Kafka does not delete a record when it is read. Instead, each topic has a **retention policy**, set by
`cleanup.policy`:

- **`delete`** (default): old data is removed after a time (`retention.ms`, 7 days by default) or once a
  partition exceeds a size (`retention.bytes`).
- **`compact`**: Kafka keeps at least **the latest record for each key** and removes older ones. This turns a
  topic into a "current state" table, for example the latest address of each customer.
- **`compact,delete`**: both at once.

Each topic can override the cluster defaults.

## Putting it together

```text
Producers ──► [ Topic: orders ]                   ──► Consumer group "billing"
               partition 0 (leader on broker 1)
               partition 1 (leader on broker 2)   ──► Consumer group "analytics"
               partition 2 (leader on broker 3)
```

Producers write to partition leaders. Each consumer group reads the whole topic independently, with the
partitions divided among the group's members.
