---
title: Data Ingestion
---

# Data Ingestion

**Data ingestion** is the process of moving data from where it is produced (source systems) to where it will
be stored and processed (a data lake, a warehouse, a streaming platform). It is the first step of every
pipeline, and often the most fragile one: sources change without warning, go down, or suddenly send ten
times more data.

## Common data sources

| Source | What it is | Typical ingestion method |
|---|---|---|
| **APIs** | Data exposed by a service over HTTP (a SaaS tool, a partner) | Scheduled pull, pagination, rate limits |
| **OLTP databases** | The operational databases behind applications (PostgreSQL, MySQL, Oracle) | Batch extracts or CDC |
| **OLAP systems** | Analytical databases and warehouses | Exports or federated queries |
| **CDC (Change Data Capture)** | A stream of every insert, update and delete, read from the database's transaction log | Debezium, cloud DMS tools, into Kafka |
| **Logs and events** | Application logs, clickstreams, IoT telemetry | Streaming through Kafka or a cloud equivalent |
| **Files** | CSV, JSON or Parquet exports dropped by other teams or partners | Object storage, SFTP |

A good log or event record captures three things:

- **Who**: the user, system or service account behind the event (a user ID, a browser user agent).
- **What**: the event itself and its metadata.
- **When**: a precise timestamp, ideally in UTC.

## Batch vs streaming

| | Batch ingestion | Streaming ingestion |
|---|---|---|
| **How** | Collects data and moves it in chunks | Moves each event (or small micro-batch) as it arrives |
| **Latency** | Minutes to hours | Milliseconds to seconds |
| **Complexity** | Simpler to build, test and rerun | More moving parts (ordering, late data, state) |
| **Good for** | Daily reports, historical loads, most analytics | Fraud detection, monitoring, real-time features |

Batch is still the right default for most analytics. Choose streaming when someone actually acts on fresh
data, not because it sounds modern.

Batches are usually triggered in one of two ways:

- **Time-based**: every hour, every night at 2 a.m.
- **Size-based**: as soon as 10,000 records or 128 MB have accumulated. Common when batching a stream into
  files.

## Push vs pull

- **Push**: the source sends data to the target (a webhook, an application writing to Kafka).
- **Pull**: the target reads data from the source (a nightly job querying a database).
- **Polling** is a form of pull: the target checks the source periodically for changes, then pulls whatever
  is new.

## Synchronous vs asynchronous ingestion

**Synchronous ingestion** chains steps that depend directly on one another:

```text
Extract (A) ──► Transform (B) ──► Load (C)
```

If A fails, B and C can't start. If B fails, the whole batch usually has to be rerun. This is typical of
classic ETL, where data must be transformed before it is loaded into the warehouse.

**Asynchronous ingestion** decouples the steps with a buffer, typically a queue or a streaming platform like
Kafka. Each event is handled individually, much like messages between microservices. If the consumer is slow
or down, events wait in the buffer instead of being lost, and each step can scale on its own.

## Batch ingestion patterns

### Full snapshot vs incremental extraction

- **Full snapshot**: copy the entire table every time. Simple and always correct, but expensive for large
  tables.
- **Incremental (differential)**: copy only what changed since the last run, usually based on an
  `updated_at` column or a CDC stream. Cheaper, but you must handle deletes and late updates carefully.

### File-based export

The source system prepares files and sends them over a standard file-exchange method: object storage, SFTP,
SCP, or EDI (Electronic Data Interchange) in some industries. This keeps the source team in control of what
is shared.

### ETL vs ELT

- **ETL** (Extract, Transform, Load): data is transformed *before* it reaches the target. Common when the
  target is expensive or strict about schemas.
- **ELT** (Extract, Load, Transform): raw data is loaded first, then transformed inside the warehouse or
  lakehouse. Now the most common approach, because storage is cheap and keeping the raw data lets you
  reprocess it later.

### Inserts, updates and batch size

Many analytical systems are slow at row-by-row inserts and updates. Write in reasonably large batches, and
prefer `MERGE` or bulk loads over thousands of single-row statements. Know your target's limits before you
design the load.

### Data migration

Moving a whole system (for example, from an on-premises warehouse to the cloud) is ingestion at its hardest.
Plan for schema differences, validate row counts and checksums, and run old and new systems in parallel
before switching over.

## Key concerns

### Throughput and scalability

Ingestion bottlenecks are common. Ask how the system behaves when:

- a source that was down for six hours comes back and sends its whole backlog at once (a **backfill**),
- traffic spikes ten times during a sales event.

A buffer (Kafka, Kinesis, Pub/Sub) absorbs spikes and protects downstream systems. Whenever possible, use
managed services that scale throughput for you. Doing it by hand is rarely worth the effort, and it's easy
to miss an edge case.

### Reliability and durability

- **Reliability**: the ingestion system is up and fails over properly when a node dies.
- **Durability**: data is never lost or corrupted once it has been accepted.

Some sources do not keep data for long (an event stream with one day of retention, a sensor with no storage).
If ingestion fails, that data is gone. Build redundancy proportional to what losing the data would cost,
counting both direct costs (lost revenue) and indirect ones (lost trust in the data).

### Idempotency

Pipelines fail and get retried. An **idempotent** load produces the same result whether it runs once or
three times, for example by overwriting a partition or using `MERGE` on a key instead of blind inserts. This
single property makes reruns safe and saves countless hours of manual cleanup.

## Understanding the payload

The **payload** is the dataset being ingested. Describe it by:

- **Kind**: the *type* (tabular, text, image, video) and the *format* (how it is encoded in bytes: CSV, JSON,
  Parquet, Avro).
- **Shape**: its dimensions, such as the number of rows and columns, or the resolution of an image.
- **Size**: the number of bytes. Large payloads can be compressed or split into chunks.
- **Schema and data types**: the fields and their types.

### Serialization

**Serialization** encodes data into bytes so it can be sent over a network or written to storage.
**Deserialization** is the reverse: turning those bytes back into usable data structures. Both sides must
agree on the format. See [Parquet](../03-file-formats/01-parquet.md) and [Avro](../03-file-formats/02-avro.md).

### Schema changes

Source schemas change all the time:

- a column is added, renamed or removed,
- a column type changes (an integer ID becomes a string),
- a new table appears.

If nothing detects these changes, pipelines break or, worse, silently load wrong data. Detect schema
changes automatically, alert on them, and decide per case whether to evolve the target schema or reject the
data.

A **schema registry** helps a lot for streaming data: it stores every version of a schema and enforces
compatibility rules so that producers can't break consumers. See
[Schema Registry](../05-apache-kafka/07-schema-registry.md).

### Metadata

Metadata is data about data: where it came from, when it was ingested, which schema version it uses, how many
records it contains. It is as important as the data itself, because without it nobody can trust or debug
what was loaded. Add ingestion metadata (source, load timestamp, batch ID) to every record or file.
