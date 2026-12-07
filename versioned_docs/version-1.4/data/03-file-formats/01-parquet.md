---
title: Apache Parquet
---

# Apache Parquet

**Apache Parquet** is an open-source **columnar** file format built for analytics. It is the default storage
format of most data lakes and lakehouses, and it is what sits underneath table formats like Apache Iceberg and
Delta Lake.

## Row-based vs columnar storage

Take a small table:

| id | name | country | amount |
|---|---|---|---|
| 1 | Alice | FR | 120 |
| 2 | Bob | DE | 45 |
| 3 | Chloé | FR | 300 |

A **row-based** format (CSV, Avro, a classic database page) stores one row after the other:

```text
1, Alice, FR, 120 | 2, Bob, DE, 45 | 3, Chloé, FR, 300
```

A **columnar** format like Parquet stores all the values of one column together:

```text
id: 1, 2, 3 | name: Alice, Bob, Chloé | country: FR, DE, FR | amount: 120, 45, 300
```

Analytical queries usually read a few columns over many rows (`SELECT country, SUM(amount) ...`). With a
columnar layout, the engine reads only the `country` and `amount` columns and skips the rest. On a table with
100 columns, that can mean reading 2% of the file instead of all of it.

Columnar storage also **compresses much better**: values in the same column have the same type and often
repeat (`FR, FR, FR, DE ...`), which compression and encoding algorithms exploit very well.

## File structure

A Parquet file is organized in a hierarchy:

```text
Parquet file
 ├── Row group 1
 │     ├── Column chunk: id       → pages
 │     ├── Column chunk: name     → pages
 │     └── Column chunk: amount   → pages
 ├── Row group 2
 │     └── ...
 └── Footer: schema, row group locations, column statistics
```

- **Row group**: a horizontal slice of the table (a set of rows), typically 128 MB or more. Row groups are the
  unit of parallelism: different tasks can read different row groups of the same file.
- **Column chunk**: the data of one column inside one row group, stored contiguously.
- **Page**: the smallest unit inside a column chunk (often around 1 MB), where encoding and compression are
  applied. A column chunk can start with a **dictionary page** (see below), followed by **data pages**.
- **Footer**: at the end of the file. It holds the schema, the location of every row group and column chunk,
  and **statistics** for each column chunk: min value, max value, and null count.

Because the footer describes the whole file, Parquet files are **self-describing**: any tool can read them
without an external schema.

## Why Parquet is fast

### Column pruning

Only the columns referenced by the query are read. This is the biggest win, and it's why `SELECT *` on wide
Parquet tables is a bad habit.

### Predicate pushdown

The engine reads the footer first. For a filter like `WHERE amount > 1000`, it checks each row group's min and
max for `amount`. If the max is 500, the whole row group is skipped without being read.

This works best when data is **sorted or clustered** on the filtered column, so each row group covers a narrow
range of values.

### Encoding

Before compression, Parquet encodes values to make them smaller:

- **Dictionary encoding**: repeated values are replaced by small integer IDs (`FR → 0, DE → 1`). Very effective
  for low-cardinality columns such as country or status.
- **Run-length encoding (RLE)**: repeated consecutive values are stored once with a count (`FR × 1000`).
- **Bit packing**: small integers are stored using only the bits they need.
- **Delta encoding**: sorted numbers or timestamps are stored as differences from the previous value.

### Compression

Each page is then compressed. Common codecs:

| Codec | Trade-off |
|---|---|
| **Snappy** | Fast to compress and decompress, moderate ratio. The default in Spark. |
| **ZSTD** | Better ratio than Snappy at similar read speed. A very good default for new tables. |
| **GZIP** | Good ratio but slow to write. Mostly legacy now. |
| **LZ4** | Very fast, lower ratio. |

## Schema evolution

Parquet files embed their schema, and readers can merge compatible schemas across files. Adding a new column
is fine: older files simply return nulls for it. Renaming or changing column types is not reliably supported
by plain Parquet. This is one of the problems table formats like
[Apache Iceberg](../06-apache-iceberg/03-schema-evolution.md) solve, by tracking columns by ID in metadata.

:::note Parquet files are immutable
You can't update a row inside a Parquet file. Changing data means writing a new file. Table formats handle
this for you by tracking which files are current.
:::

## Example with PySpark

```python
df = spark.read.json("s3://bucket/raw/orders/")

(df.write
   .mode("overwrite")
   .partitionBy("order_date")
   .option("compression", "zstd")
   .parquet("s3://bucket/silver/orders/"))

# Only two columns are read, and row groups are skipped using min/max statistics
revenue = (spark.read.parquet("s3://bucket/silver/orders/")
             .filter("amount > 1000")
             .groupBy("country")
             .sum("amount"))
```

## Best practices

- **Avoid small files.** Aim for files of roughly 128 MB to 1 GB. Thousands of tiny files make queries slow
  because every file must be opened and its footer read.
- **Partition by columns used in filters**, usually a date, without creating too many partitions. See
  [partitioning](../02-storage/02-data-lake.md#partitioning).
- **Sort data within files** on frequently filtered columns, to make min/max statistics effective.
- **Choose the codec deliberately**: ZSTD for most tables, Snappy when write speed matters most.
- **Select only the columns you need** in queries.

## When to use Parquet

- Analytical tables in a data lake or lakehouse.
- Intermediate and final outputs of batch pipelines.
- Machine learning training datasets and feature tables.
- Long-term storage of logs and events for analysis.

Parquet is a poor fit for writing one record at a time (streaming ingestion, message queues). For that, a
row-based format like [Avro](./02-avro.md) is better. A common pattern is to receive events in Avro and
periodically convert them to Parquet for analytics.
