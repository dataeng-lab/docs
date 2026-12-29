---
title: Data Lakes and Lakehouses
---

# Data Lakes and Lakehouses

Analytical data has historically lived in one of two places: a **data warehouse** or a **data lake**. The
**lakehouse** combines the strengths of both. This page explains each, the main architecture patterns built
on top of them, and how to lay out data so queries stay fast.

## Three layers of any analytical platform

Whatever the technology, an analytical platform has three layers:

- **Storage**: where the data is kept (files in object storage, a database's disks).
- **Compute**: the engines that run queries and transformations (Spark, Trino, a warehouse engine).
- **Consumption**: BI tools, notebooks, APIs and applications that use the results.

Modern platforms **separate storage from compute**: data sits in cheap object storage, and any number of
engines can read it. Each layer then scales independently, and you pay for compute only when you use it.

## Data warehouse

A **data warehouse** stores structured, cleaned data in tables, optimized for SQL analytics.

- **Strengths**: strong data quality, schemas enforced on write, ACID transactions, fast SQL, mature
  security.
- **Weaknesses**: historically limited to structured data, proprietary storage formats (your data is locked in
  one vendor's engine), and cost that grows quickly with volume. Not well suited to machine learning on raw
  data, images or text.

## Data lake

A **data lake** stores any kind of data (structured, semi-structured like JSON, unstructured like images or
logs) as files in cheap storage, usually object storage or HDFS. Data is often kept in its raw form.

- **Strengths**: cheap, scalable, open file formats (Parquet, Avro, ORC), and flexible: you store everything
  now and decide how to use it later.
- **Weaknesses**: the flexibility comes at a price. A lake works at the **file** level, so on its own it has:
  - **no transactions**: a job that fails halfway leaves partial files, and readers may see half-written
    data,
  - **no consistency or isolation** between concurrent readers and writers,
  - **no enforced schema or data quality**: anything can be written, so bad data accumulates,
  - **no efficient updates or deletes**: changing one row means rewriting whole files.

Left unmanaged, a data lake becomes a **data swamp**: lots of data, little of it trustworthy or findable.

### Principles for a healthy data lake

- **Keep raw data, immutable.** Store events as they arrived (an event-sourcing mindset: store now, analyze
  later). You can always rebuild downstream tables from it, and it doubles as a backup.
- **Organize data in layers** for different users and quality levels (see
  [the medallion architecture](#the-medallion-architecture)).
- **Stay open.** Use open file and table formats so you can change engines without migrating data, and avoid
  depending on a single tool or vendor.
- **Plan for performance** from the start: partitioning, file sizes and formats are hard to change once
  petabytes are written.
- **Govern it**: catalog the data, track lineage, and control access. See
  [Data Governance](../07-data-governance/index.md).

## Lakehouse

A **lakehouse** adds warehouse capabilities directly on top of data lake storage. The key ingredient is an
**open table format**, such as [Apache Iceberg](../06-apache-iceberg/01-architecture.md), **Delta Lake**, or
**Apache Hudi**. The data stays in Parquet files in object storage, and the table format adds a metadata layer
that tracks exactly which files belong to the table at each point in time.

That metadata layer brings:

- **ACID transactions**: a write is either fully visible or not visible at all.
- **Updates, deletes and `MERGE`**, without rewriting the whole table by hand.
- **Schema enforcement and evolution**.
- **Time travel**: query the table as it was yesterday, or roll back a bad write.
- **Faster queries**: file-level statistics let engines skip files that can't match a filter.

| | Data warehouse | Data lake | Lakehouse |
|---|---|---|---|
| **Data types** | Structured | Any | Any |
| **Storage format** | Proprietary | Open files | Open files + open table format |
| **Transactions** | Yes | No | Yes |
| **Updates and deletes** | Yes | Painful | Yes |
| **Cost of storage** | High | Low | Low |
| **Engines** | One | Many | Many |

## Architecture patterns

### The medallion architecture

The most common way to organize a lake or lakehouse is in three layers of increasing quality:

| Layer | Contains | Typical users |
|---|---|---|
| **Bronze** (raw) | Data exactly as ingested, with ingestion metadata | Data engineers |
| **Silver** (cleaned) | Deduplicated, validated, typed and conformed data | Data engineers, data scientists |
| **Gold** (curated) | Business-level aggregates and models, ready for reporting | Analysts, BI tools, applications |

Each layer is built from the previous one, so any layer can be rebuilt if the logic changes.

### Lambda architecture

The **Lambda architecture** handles both historical and real-time data with two parallel paths:

- a **batch layer** recomputes accurate results over all the data, periodically,
- a **speed layer** (real-time layer) processes recent events immediately, with approximate results,
- a **serving layer** merges both views to answer queries.

Its main drawback is that the same logic must be written and maintained twice, once for batch and once for
streaming, and the two often drift apart.

### Kappa architecture

The **Kappa architecture** simplifies Lambda by keeping **only the streaming path**. All data flows through a
durable log such as Kafka. To reprocess history, you replay the log from the beginning through a new version
of the streaming job.

Today, engines like Spark Structured Streaming and Flink, combined with table formats that support both
streaming and batch reads, make a single code path practical in many cases.

## Data layout: partitioning and bucketing

How files are organized on disk often matters more for performance than the engine you use.

### Partitioning

**Partitioning** splits a table into folders based on the values of one or more columns:

```text
orders/
  order_date=2026-12-05/
  order_date=2026-12-06/
  order_date=2026-12-07/
```

A query with `WHERE order_date = '2026-12-07'` reads only one folder and skips the others. This is called
**partition pruning** (or data pruning).

How to choose partition columns:

- **Partition on columns used in filters**, typically a date.
- **Prefer low to medium cardinality.** Partitioning by `customer_id` creates millions of tiny folders and
  files, which is worse than no partitioning at all.
- **Keep partitions balanced.** If one partition holds 90% of the data, the work becomes skewed and one task
  ends up doing most of it.
- **Aim for reasonably large files** inside each partition (hundreds of MB), not thousands of small ones.

Partitions can be written in two ways:

- **Static partitioning**: the job explicitly says which partition it writes (`PARTITION (order_date =
  '2026-12-07')`).
- **Dynamic partitioning**: the engine reads the partition values from the data and creates the right folders
  automatically.

Iceberg goes further with **hidden partitioning**: the table derives partition values from a column (for
example, `days(order_ts)`), and users simply filter on `order_ts` without knowing how the table is
partitioned. See [Iceberg partitioning](../06-apache-iceberg/04-partitioning.md).

### Bucketing

**Bucketing** splits data into a fixed number of files (buckets) by hashing a column, such as `customer_id`
into 32 buckets. All rows with the same key end up in the same bucket.

It helps with:

- **joins and aggregations on the bucketed column**: if two tables are bucketed the same way, they can be
  joined bucket by bucket without shuffling data across the cluster,
- **high-cardinality columns** that are bad partition keys.

Partitioning and bucketing are often combined: partition by date, bucket by customer within each date.

## Case study: incremental updates at Uber

Uber's data platform illustrates why lakes needed more than plain files. They had two kinds of datasets:

- **append-only** data, such as trip events, which is easy to handle in a lake,
- **append-plus-update** data, such as trip records that change as a trip progresses, which is hard.

Rewriting whole tables for every update was far too slow. Their approach:

- **Never read the whole dataset**: process only what changed.
- **Spread data across many files in each partition**, so writes can run in parallel and an update rewrites
  only the files that contain the changed records.
- **Keep a global index** that maps each record key to the file where it lives, so an update can find its file
  directly.

![Upserts using a lookup of record locations](./img/update_insert.png)

The index needs fast, consistent reads and writes at very high volume. Uber chose **HBase** over Cassandra
because HBase offers strong consistency for reads and writes out of the box (no consistency levels to tune)
and automatically rebalances tables across the cluster.

![Global indexing system](./img/indexing_system.png)

This work led to **Apache Hudi**, one of the three main open table formats today. Read more in Uber's article
on [data partitioning and global indexing](https://www.uber.com/blog/data-partitioning-global-indexing/).
