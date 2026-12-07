---
title: ksqlDB
---

# ksqlDB

**ksqlDB** (formerly KSQL) is a **streaming database** built on top of Kafka. It lets you write stream
processing in SQL instead of Java. Under the hood, each persistent query runs as a
[Kafka Streams](./05-kafka-streams.md) application inside the ksqlDB server.

It is developed by Confluent under the Confluent Community License, not by the Apache Kafka project.

## Components

- **ksqlDB server**: runs the queries. Servers with the same `ksql.service.id` form a cluster and share the
  work.
- **ksqlDB CLI**: an interactive SQL shell that connects to a server.
- **REST API**: what the CLI and other clients use. Default port **8088**.

```bash
docker exec -it ksqldb-cli ksql http://ksqldb-server:8088
```

## Streams and tables

ksqlDB has the same two concepts as Kafka Streams:

- a **STREAM** is an append-only sequence of events, like a KStream;
- a **TABLE** holds the latest value per key, like a KTable.

```sql
-- Declare a stream over an existing topic
CREATE STREAM orders (
  order_id VARCHAR KEY,
  customer_id VARCHAR,
  amount DOUBLE
) WITH (KAFKA_TOPIC = 'orders', VALUE_FORMAT = 'AVRO');

-- Persistent query: a continuously updated table, backed by a new topic
CREATE TABLE revenue_per_customer AS
  SELECT customer_id, SUM(amount) AS total
  FROM orders
  GROUP BY customer_id
  EMIT CHANGES;
```

The result of an aggregation (`GROUP BY`) is always a **TABLE**, because each key has one current value.

## Query types

| Type | Behavior | Example |
|---|---|---|
| **Push query** | Runs continuously and pushes new results as they happen | `SELECT * FROM orders EMIT CHANGES;` |
| **Pull query** | Returns the current value and finishes, like a normal database query | `SELECT total FROM revenue_per_customer WHERE customer_id = 'c42';` |
| **Persistent query** | `CREATE STREAM/TABLE ... AS SELECT`. Runs on the server and writes to a Kafka topic | See above |

## Good to know

- **Not ANSI SQL**: the syntax looks familiar but has streaming-specific extensions (`EMIT CHANGES`,
  `WINDOW TUMBLING`, ...) and doesn't support everything a relational database does.
- **Metadata** (stream and table definitions) is stored in an internal Kafka topic, the **command topic**.
  To protect your definitions, secure that topic.
- **Topic creation**: ksqlDB uses the Admin API to create output topics itself, even if automatic topic
  creation is disabled on the brokers.
- **Exactly-once** processing can be enabled with `processing.guarantee=exactly_once_v2`.
- **Security**: supports TLS, SASL, Kafka ACLs and Schema Registry integration.

ksqlDB is a good fit for filtering, enriching and aggregating streams quickly. For complex logic or custom
code, use Kafka Streams directly.
