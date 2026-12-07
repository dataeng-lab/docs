---
title: Kafka Connect
---

# Kafka Connect

**Kafka Connect** is a framework for moving data **between Kafka and other systems** (databases, object
storage, search engines, SaaS APIs) **without writing code**. You describe a pipeline in a JSON configuration,
and Connect runs it, scales it and recovers from failures.

Writing your own producer to copy a database table into Kafka looks easy. Making it reliable is not: you have
to track what was already copied, restart after crashes, handle schema changes and scale out. Connect solves
these problems once for everyone, and hundreds of ready-made connectors exist (JDBC, Debezium CDC, S3,
Elasticsearch, BigQuery...).

## Components

### Connectors

A **connector** defines *where* data is copied from or to.

- **Source connector**: reads from an external system and **writes to Kafka** (e.g. database → topic).
- **Sink connector**: **reads from Kafka** and writes to an external system (e.g. topic → S3).

The connector doesn't move data itself. It decides how many tasks to run, splits the work between them
(for example, one table per task), and passes each task its configuration.

### Tasks

**Tasks** do the actual copying. Parallelism is set by `tasks.max`: a JDBC source with 10 tables and
`tasks.max=5` can give each task 2 tables. A sink's parallelism is also limited by the number of partitions
of the topic.

### Workers

**Workers** are the JVM processes that run connectors and tasks. They:

- expose the REST API used to manage connectors,
- store connector configurations,
- start connectors and tasks with the right configuration,
- commit offsets (how far each source or sink has progressed),
- restart failed work.

Two modes:

| Mode | How it works | Use for |
|---|---|---|
| **Standalone** | One process, state kept in a local file | Development, tests |
| **Distributed** | Several workers with the same `group.id`, state kept in Kafka topics | Production |

In distributed mode, if a **worker** dies, its tasks are rebalanced onto the remaining workers. If a **task**
fails because of an error (for example, a bad record), it is marked `FAILED` and not moved automatically:
you fix the cause and restart it through the REST API.

### Converters and transforms

- **Converters** translate between Kafka's bytes and Connect's internal data format: `JsonConverter` (part of
  Kafka), `AvroConverter` or `ProtobufConverter` (provided with [Schema Registry](./07-schema-registry.md)).
  They are set with `key.converter` and `value.converter`.
- **Single Message Transforms (SMTs)** make small changes to each record in flight: rename a field, mask a
  value, route to another topic. Heavier logic belongs in a stream processor.

## Internal topics

In distributed mode, workers share their state through three compacted topics:

| Setting | Default name used in examples | Stores |
|---|---|---|
| `config.storage.topic` | `connect-configs` | Connector and task configurations |
| `offset.storage.topic` | `connect-offsets` | Source connector offsets (what has been read) |
| `status.storage.topic` | `connect-status` | Current state of each connector and task |

Sink connectors track their progress as normal consumer group offsets (group `connect-<connector name>`).

## REST API

Workers listen on port **8083** by default.

```bash
# Worker version
curl http://localhost:8083/

# Connector plugins installed on the worker
curl http://localhost:8083/connector-plugins

# Running connectors, and the status of one
curl http://localhost:8083/connectors
curl http://localhost:8083/connectors/source-file-config/status

# Restart a connector and its failed tasks
curl -X POST "http://localhost:8083/connectors/source-file-config/restart?includeTasks=true&onlyFailed=true"

# Delete a connector
curl -X DELETE http://localhost:8083/connectors/source-file-config
```

## Example: file source and sink

These simple connectors ship with Kafka and are good for learning. Use real connectors in production.

Copy each line of a file into a topic:

```bash
curl -X POST http://localhost:8083/connectors \
  -H "Content-Type: application/json" \
  -d '{
    "name": "source-file-config",
    "config": {
      "connector.class": "FileStreamSource",
      "file": "/tmp/input.txt",
      "topic": "kafka-connect-topic"
    }
  }'
```

Write the topic's records to another file:

```bash
curl -X POST http://localhost:8083/connectors \
  -H "Content-Type: application/json" \
  -d '{
    "name": "sink-file-config",
    "config": {
      "connector.class": "FileStreamSink",
      "file": "/tmp/output.txt",
      "topics": "kafka-connect-topic"
    }
  }'
```

Note the difference: a source writes to one `topic`, a sink reads from a list of `topics`.

## Handling bad records

By default, a task fails at the first record it can't convert or write. For sinks, you can instead send
problem records to a **dead letter queue**:

```json
"errors.tolerance": "all",
"errors.deadletterqueue.topic.name": "dlq-orders-sink",
"errors.deadletterqueue.context.headers.enable": "true"
```

## Common errors with the JDBC connector

- **Wrong connection string**: check the JDBC URL, host, port and database name.
- **Driver not found**: the JDBC driver JAR must be on the worker's plugin path, next to the connector.
- **Missing permissions**: the database user must be allowed to read the table (source) or create and write
  it (sink).
- **Missing timestamp or ID column** for incremental mode: without one, the connector can't tell which rows
  are new.

For capturing every change in a database (inserts, updates and deletes), prefer a **CDC** connector such as
**Debezium**, which reads the database log instead of polling the tables. See
[Data Ingestion](../01-fundamentals/03-data-ingestion.md).
