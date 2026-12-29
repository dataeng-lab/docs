---
title: Apache Avro
---

# Apache Avro

**Apache Avro** is a **row-based** data serialization format. Each record is written as a whole, one after
the other, in a compact binary encoding, and every Avro file carries the **schema** that describes its
records.

Where [Parquet](./01-parquet.md) is optimized for reading a few columns from many rows, Avro is optimized for
writing and reading **whole records**, one at a time. That makes it the usual choice for streaming,
messaging, and exchanging data between systems.

## Schemas

An Avro schema is written in JSON. It names the record and lists its fields with their types:

```json
{
  "type": "record",
  "name": "Order",
  "namespace": "com.example.sales",
  "fields": [
    {"name": "order_id", "type": "long"},
    {"name": "customer_id", "type": "string"},
    {"name": "amount", "type": "double"},
    {"name": "coupon", "type": ["null", "string"], "default": null}
  ]
}
```

- Primitive types include `null`, `boolean`, `int`, `long`, `float`, `double`, `bytes` and `string`.
- Complex types include `record`, `enum`, `array`, `map`, `union` and `fixed`.
- A **union** with `null`, such as `["null", "string"]`, is how a field is made optional.
- **Logical types** add meaning on top of primitive types, such as `date`, `timestamp-millis` or `decimal`.

Because the binary data contains no field names, only values, it is very compact. A reader needs the schema
to decode it.

## Where the schema lives

- **Avro data files** (`.avro`, "object container files") store the schema once in the file header, followed
  by blocks of records. The files are self-describing, compressible (Snappy, Deflate, ZSTD), and splittable
  for parallel processing.
- **Messages** (for example on Kafka) usually don't include the full schema, which would be wasteful for every
  message. Instead, each message carries a small **schema ID**, and the schema itself is stored in a
  [Schema Registry](../05-apache-kafka/07-schema-registry.md).

## Encodings

Avro supports two encodings:

- **Binary**: compact and fast. Used in practice.
- **JSON**: human-readable, mainly for debugging.

## Schema evolution

Avro's strongest feature is **schema evolution**. A reader decodes data with two schemas: the **writer's
schema** (the one used when the data was written) and its own **reader's schema**. Avro resolves the
differences by field name:

- a field in the writer's schema but not in the reader's schema is **ignored**,
- a field in the reader's schema but not in the writer's schema takes its **default value**,
- some type promotions are allowed, such as `int` to `long` or `float` to `double`.

This is why **every new field should have a default value**: it lets old and new producers and consumers keep
working together while you roll out a change.

| Change | Safe? |
|---|---|
| Add a field with a default | Yes |
| Remove a field that has a default | Yes |
| Add a field without a default | Breaks readers of old data |
| Rename a field | Only with an `aliases` entry |
| Change a type incompatibly (`string` to `int`) | No |

## Avro vs Parquet

| | Avro | Parquet |
|---|---|---|
| **Layout** | Row-based | Columnar |
| **Best at** | Writing and reading whole records | Scanning a few columns over many rows |
| **Typical use** | Kafka messages, streaming, data exchange, landing raw data | Analytical tables, data lakes |
| **Schema evolution** | Excellent, resolved by field name with defaults | Limited on its own (table formats add more) |
| **Compression** | Good | Usually much better |

The two complement each other: ingest events in Avro, then convert them to Parquet (or an Iceberg table) for
analytics.
