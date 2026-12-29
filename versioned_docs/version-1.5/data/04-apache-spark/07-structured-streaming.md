---
title: Structured Streaming
---

# Structured Streaming

**Structured Streaming** is Spark's engine for processing data that keeps arriving, such as events from
Kafka or files landing in a folder. Its main idea is simple: **a stream is a table that keeps growing**. You
write the same DataFrame code as for batch, and Spark runs it incrementally as new data arrives.

```python
from pyspark.sql import functions as F

events = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "broker:9092")
    .option("subscribe", "clicks")
    .load()
)

clicks = events.select(
    F.from_json(F.col("value").cast("string"), "user_id STRING, page STRING, ts TIMESTAMP").alias("e")
).select("e.*")

query = (
    clicks.groupBy("page").count()
    .writeStream
    .outputMode("complete")
    .format("console")
    .option("checkpointLocation", "/checkpoints/page_counts")
    .start()
)
```

By default, Spark processes the stream in **micro-batches**: every few seconds it picks up the new data, runs
the query on it, updates the result and writes it out.

## Sources and sinks

| Sources (input) | Notes |
|---|---|
| **Kafka** | The most common source; replayable, supports exactly-once. See [Kafka](../05-apache-kafka/01-concepts.md) |
| **Files** (Parquet, JSON, CSV, ORC...) in a folder on HDFS or S3 | Picks up new files as they appear |
| **Table formats** (Delta, Iceberg) | Read a table's changes as a stream |
| **Socket**, **rate** | Testing only |

| Sinks (output) | Notes |
|---|---|
| **Kafka** | At-least-once |
| **Files** and table formats | Exactly-once |
| **foreachBatch** | Run any batch code on each micro-batch, for example write to a database or merge into a table |
| **Console**, **memory** | Testing and debugging only |

## Output modes

The output mode says **what gets written** each time the result changes.

| Mode | Writes | Typical use |
|---|---|---|
| **Append** (default) | Only new rows that will never change again | Filtering, enriching events; aggregations with a watermark |
| **Update** | Only rows that changed since the last trigger | Running counts written to a key-value store |
| **Complete** | The whole result table, every time | Small aggregated results (dashboards) |

Not every mode works with every query. For example, an aggregation without a watermark can't use append mode,
because Spark never knows when a group is final.

## Triggers

The trigger says **when** Spark processes new data.

```python
.trigger(processingTime="1 minute")   # a micro-batch every minute
.trigger(availableNow=True)           # process everything available, then stop
```

| Trigger | Behavior |
|---|---|
| *(none)* | Start the next micro-batch as soon as the previous one finishes |
| `processingTime="30 seconds"` | Fixed interval micro-batches |
| `availableNow=True` | Process all pending data (in several batches), then stop. Ideal for streaming code run on a schedule, like a cheaper batch job |
| `continuous="1 second"` | Experimental low-latency mode (milliseconds), with limited operations and at-least-once guarantees |

`availableNow` replaces the older `once=True` trigger.

## Event time

Each event has two times:

- **Event time**: when it actually happened, stored in the data (the `ts` column).
- **Processing time**: when Spark sees it.

They differ because of network delays, retries or a phone that was offline. For correct results, aggregate on
**event time**:

```python
clicks.groupBy(F.window("ts", "10 minutes"), "page").count()
```

`window` supports **tumbling** windows (fixed, non-overlapping: `window("ts", "10 minutes")`) and **sliding**
windows (`window("ts", "10 minutes", "5 minutes")`, overlapping). `session_window` groups events separated
by less than a given gap.

## Watermarks

With event time comes a problem: an event for 10:05 might arrive at 10:40. How long should Spark keep the
10:00 to 10:10 window open? Forever means its state grows without limit.

A **watermark** tells Spark how late data can be:

```python
(clicks
    .withWatermark("ts", "15 minutes")
    .groupBy(F.window("ts", "10 minutes"), "page")
    .count())
```

Spark tracks the maximum event time it has seen. The watermark is that value minus 15 minutes. Once the
watermark passes the end of a window:

- the window is considered **final**, so in append mode it can be written out,
- its state is **dropped** from memory,
- later events for that window are **ignored**.

Choose the delay as a trade-off: longer means more complete results, but more state kept in memory and later
output.

## Checkpoints and fault tolerance

Every streaming query needs a **checkpoint location** on reliable storage (HDFS, S3...). Spark stores there:

- the offsets of the data each micro-batch read (for example, Kafka offsets),
- the state of aggregations and joins,
- which batches were committed to the sink.

If the query crashes or is restarted, it resumes exactly where it stopped. Don't delete the checkpoint, and
don't reuse one between different queries. Some query changes (for example, changing the aggregation keys)
are incompatible with an existing checkpoint.

## Exactly-once

Structured Streaming can guarantee that each input record affects the output **exactly once**, even after
failures. It needs three things:

1. A **replayable source** (Kafka, files) so Spark can re-read data after a failure.
2. **Checkpointing**, so Spark knows which offsets were processed.
3. An **idempotent or transactional sink** (files, Delta, Iceberg), so re-writing a batch doesn't duplicate it.

The Kafka sink is at-least-once: after a failure, some records can be written twice. Consumers should then
deduplicate, for example with `dropDuplicates` on an event ID combined with a watermark.

## Practical notes

- **Schema inference** is off by default for file sources in streaming. Provide a schema, or set
  `spark.sql.streaming.schemaInference=true`.
- **Rate limiting**: `maxFilesPerTrigger` (file source) and `maxOffsetsPerTrigger` (Kafka) cap how much data a
  micro-batch reads. Useful when catching up on a large backlog.
- **Chained aggregations**: older versions allowed only one stateful aggregation per query. Spark 3.5+ lifts
  some of these limits, but keeping one aggregation per query is still the simplest design.
- Monitor queries with `query.lastProgress`, `query.status` or the **Structured Streaming** tab of the Spark
  UI: watch input rate versus processing rate, and batch duration versus trigger interval.
