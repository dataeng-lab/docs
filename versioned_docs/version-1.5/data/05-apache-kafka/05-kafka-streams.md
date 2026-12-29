---
title: Kafka Streams
---

# Kafka Streams

**Kafka Streams** is a Java library for building applications that read from Kafka topics, process the data
and write the results back to Kafka. It follows a simple loop: **consume → process → produce**.

What makes it different from Spark or Flink is that **there is no cluster to run**. A Kafka Streams app is a
normal Java application, running in your own JVM, not inside the brokers. To scale, you start more instances
of it, and Kafka divides the partitions among them, exactly like a [consumer group](./03-consumers.md).

## Stream processing in context

There are three common ways to process data:

| Paradigm | Data | Latency | Example |
|---|---|---|---|
| **Request-response** (OLTP) | One request at a time | Milliseconds | A web API reading a database |
| **Batch processing** | A bounded dataset | Minutes to hours | A nightly Spark job |
| **Stream processing** | An unbounded, never-ending flow | Milliseconds to seconds | Fraud detection on payments |

A **data stream** is an **unbounded** dataset: it keeps growing. Event streams are ordered (deposit before
withdrawal), immutable (a past transaction can't be changed) and replayable (Kafka keeps them on disk).

## A first example

Count orders per customer and write the running totals to a topic:

```java
StreamsBuilder builder = new StreamsBuilder();

KStream<String, Order> orders = builder.stream("orders");

orders
    .filter((key, order) -> order.amount() > 0)
    .groupBy((key, order) -> order.customerId())
    .count()
    .toStream()
    .to("orders-per-customer");

KafkaStreams app = new KafkaStreams(builder.build(), props);
app.start();
```

- `StreamsBuilder` describes the **topology**: a graph where nodes are processing steps and edges are streams.
- `KafkaStreams` runs that topology, using one or more threads (`num.stream.threads`).

There are two APIs: the high-level **Streams DSL** shown above (`filter`, `map`, `join`, `aggregate`...),
and the low-level **Processor API** for full control over each record and state store.

## Streams and tables

Kafka Streams gives you two ways to look at a topic:

| Abstraction | Each record means | Reads | Typical topic |
|---|---|---|---|
| **KStream** | A new, independent event (insert) | Its share of the partitions | Clicks, payments |
| **KTable** | The latest value for a key (upsert) | Its share of the partitions | Customer profiles |
| **GlobalKTable** | The latest value for a key (upsert) | **All** partitions, on every instance | Small reference data, such as country codes |

For example, two records `alice → Paris` then `alice → Lyon`:

- as a **KStream**, they are two events: Alice was in Paris, then in Lyon;
- as a **KTable**, the second replaces the first: Alice is in Lyon.

In a KTable, a record with a **null value** deletes the key.

A KStream–KTable join enriches each event with the current table value for its key, and the result is a new
**KStream**. A GlobalKTable is handy for joins on a key other than the stream's key, because every instance has
the full table.

## Stateless and stateful operations

- **Stateless** operations look at one record at a time: `filter`, `map`, `flatMap`, `peek` (run a side effect,
  such as logging, without changing the stream). They need no storage.
- **Stateful** operations need to remember previous records: `count`, `aggregate`, `reduce`, joins and windows.

### State stores

Stateful operations keep their data in **state stores**: local key-value stores, RocksDB by default, on the
instance's disk. They are fast because they are local.

They are also fault-tolerant: every change is written to a compacted **changelog topic** in Kafka. If an
instance dies, another one rebuilds the store by replaying the changelog before it starts processing.

Replaying a large changelog can take a while. `num.standby.replicas` (default 0) keeps **warm copies** of each
store on other instances, so a failover takes seconds instead of minutes.

## Time

Many operations depend on time, and there are several clocks:

- **Event time**: when the event actually happened. The producer sets it in the record timestamp. This is
  usually what you want.
- **Ingestion (log append) time**: when the broker received the record, if the topic uses
  `message.timestamp.type=LogAppendTime`.
- **Processing time**: when the application processes the record. It depends on lag and restarts, so it is
  unreliable for business logic.

Standardize time zones across your applications (store timestamps in UTC).

## Windows

Windowing groups records into time slices, for example "orders per customer per 5 minutes".

| Window | Description | Example |
|---|---|---|
| **Tumbling** | Fixed size, no overlap | Totals for 10:00–10:05, 10:05–10:10 |
| **Hopping** | Fixed size, overlapping, advancing by a step | 5-minute windows every minute |
| **Sliding** | Defined by the maximum time difference between two records | Events within 10 s of each other |
| **Session** | Grouped by activity, closed after a gap of inactivity | One user's browsing session |

### Grace period and late records

Records often arrive out of order. The **grace period** defines how long a window stays open after its end
time to accept late records:

```java
TimeWindows.ofSizeAndGrace(Duration.ofMinutes(5), Duration.ofMinutes(1))
```

A record that arrives after `window end + grace period` is **dropped**. Only after the grace period is the
window's result final.

## Processing guarantees

Set with `processing.guarantee`:

- **`at_least_once`** (default): no record is lost, but after a failure some may be processed twice.
- **`exactly_once_v2`**: reading the input, updating state stores and writing the output happen in one Kafka
  [transaction](./02-producers.md#transactions). After a failure, each record affects the result exactly once.

Exactly-once has a small cost in throughput and latency, and it only covers data inside Kafka. Writes to
external systems from your code are not included.

## Kafka Streams vs other tools

- Use **Kafka Streams** for event-driven microservices that read from and write to Kafka.
- Use **[ksqlDB](./08-ksqldb.md)** to write the same kind of logic in SQL.
- Use **Spark Structured Streaming** or **Flink** for large analytical pipelines, or when sources and sinks are
  not Kafka. See [Structured Streaming](../04-apache-spark/07-structured-streaming.md).
