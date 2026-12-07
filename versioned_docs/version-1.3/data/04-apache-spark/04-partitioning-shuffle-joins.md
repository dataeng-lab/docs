---
title: Partitioning, Shuffle and Joins
---

# Partitioning, Shuffle and Joins

Most slow Spark jobs are slow for one of three reasons: the data is split into the wrong number of pieces,
too much data moves across the network, or one piece is much bigger than the others. All three come down to
**partitions**.

## Partitions

A DataFrame is split into **partitions**: chunks of rows that are processed independently. Each partition is
processed by one task on one core. So:

- the number of partitions sets the **maximum parallelism** of a stage,
- the size of a partition sets how much **memory** one task needs.

Where partitions come from:

- **Reading files**: Spark splits input into chunks of up to `spark.sql.files.maxPartitionBytes`
  (128 MB by default). A 10 GB Parquet dataset gives roughly 80 partitions.
- **After a shuffle**: the number is `spark.sql.shuffle.partitions` (200 by default), unless AQE coalesces
  them.
- **Explicitly**: with `repartition()` or `coalesce()`.

### How many partitions?

Both extremes hurt:

| Too few partitions | Too many partitions |
|---|---|
| Some cores sit idle | Scheduling overhead: thousands of tiny tasks |
| Each task handles a lot of data: memory pressure, spills to disk | Many small output files |
| More sensitive to skew | More shuffle blocks and network requests |

Rules of thumb:

- Aim for **100 MB to 200 MB per partition** in memory.
- Have at least **2 to 3 times as many partitions as cores** in the cluster, so fast tasks can pick up more
  work while slow ones finish.
- A task should run for at least **~100 ms**. Shorter than that, scheduling overhead dominates.

With AQE enabled, you can set `spark.sql.shuffle.partitions` fairly high and let Spark coalesce small
partitions automatically.

### repartition, coalesce and partitionBy

These three are often confused.

| Method | What it does | Shuffle? | Use it to |
|---|---|---|---|
| `repartition(n)` or `repartition("col")` | Redistributes rows into `n` partitions, evenly or by column hash | Yes, full shuffle | Increase parallelism, or co-locate rows with the same key |
| `coalesce(n)` | Merges existing partitions into fewer ones | No | Reduce the number of partitions cheaply, for example before writing |
| `write.partitionBy("col")` | Writes one folder per value on disk (`country=FR/`) | No (it's about the output layout) | Let future queries skip folders they don't need |

```python
# Reduce 2,000 small partitions to 50 output files, without a shuffle
df.coalesce(50).write.parquet("s3://bucket/out/")

# Partition the output on disk by date, so queries on one day read one folder
df.write.partitionBy("event_date").parquet("s3://bucket/events/")
```

:::warning
`coalesce(1)` makes the **whole previous stage** run on a single core, because Spark doesn't add a shuffle to
split the work. If you really need one output file, `repartition(1)` is often faster: the heavy work stays
parallel and only the final write is single-threaded.
:::

`partitionBy` on a high-cardinality column (a user ID, a timestamp) creates millions of folders and tiny
files. Partition on a column with a moderate number of values, usually a date. See
[Data Lake](../02-storage/02-data-lake.md).

## The shuffle

A **shuffle** redistributes data so that all rows with the same key end up in the same partition. It is
needed by every wide transformation: `groupBy`, `join`, `distinct`, `orderBy`, `repartition`.

What happens during a shuffle:

1. Each task of the first stage computes, for each row, which target partition it belongs to (hash of the
   key), then **sorts and writes** its output to local disk, grouped by target partition.
2. Tasks of the next stage **fetch** their blocks from every executor over the network.

So a shuffle costs **serialization, disk writes, network transfer and deserialization**, often for the whole
dataset. It is usually the most expensive step of a job.

How to reduce it:

- **Filter and select early**, so less data is shuffled. Catalyst does some of this for you.
- **Aggregate before shuffling**. DataFrame aggregations already do a partial aggregation on each partition
  first (`partial_count` in the plan). With RDDs, prefer `reduceByKey` over `groupByKey` for the same reason.
- **Broadcast small tables** instead of shuffling both sides of a join (see below).
- **Avoid unnecessary `repartition()`** calls and global `orderBy` when you only need sorting within groups.

## Join strategies

How Spark joins two DataFrames depends mostly on their sizes.

### Broadcast hash join (big table + small table)

Spark sends a full copy of the small table to **every executor**. Each task then joins its partition of the
big table locally, using a hash table built from the small one. **The big table is never shuffled.**

Spark chooses it automatically when one side is smaller than `spark.sql.autoBroadcastJoinThreshold`
(10 MB by default). You can also force it:

```python
from pyspark.sql.functions import broadcast

orders.join(broadcast(countries), "country_code")
```

Keep the broadcast side small (tens or a few hundred MB at most): it must fit in the driver's memory and in
every executor's memory.

### Sort-merge join (big table + big table)

The default for two large tables:

1. **Shuffle** both tables by the join key, so matching keys land in the same partition.
2. **Sort** each partition by the key.
3. **Merge**: walk through both sorted sides together, like merging two sorted lists.

It scales to any size because it can spill to disk, but it pays for two shuffles and two sorts.

### Shuffle hash join

Both sides are shuffled, then a hash table is built from the smaller side of each partition instead of
sorting. It avoids the sort but needs each partition of the smaller side to fit in memory. Spark uses it only
in specific cases (or when AQE decides it's safe).

### Bucketed join

If you join the same large tables on the same key again and again, you can pay the shuffle **once, at write
time**, by **bucketing** both tables:

```python
(orders.write
    .bucketBy(64, "customer_id")
    .sortBy("customer_id")
    .saveAsTable("orders_bucketed"))

(customers.write
    .bucketBy(64, "customer_id")
    .sortBy("customer_id")
    .saveAsTable("customers_bucketed"))

# This join needs no shuffle: matching buckets are already aligned
spark.table("orders_bucketed").join(spark.table("customers_bucketed"), "customer_id")
```

Both tables need the same number of buckets on the same key, and must be saved as tables (bucketing
information lives in the metastore). Table formats such as [Iceberg](../06-apache-iceberg/01-architecture.md)
offer their own bucket partitioning.

### Small table + small table

Let Spark decide. With AQE, it will usually pick a broadcast join.

### Summary

| Situation | Strategy | Shuffle |
|---|---|---|
| One side small (under ~10 to 100 MB) | Broadcast hash join | None |
| Both sides large | Sort-merge join | Both sides |
| Both sides large, joined often on the same key | Bucketed tables | None at query time |

## Data skew

**Skew** means a few keys have far more rows than the others. Their partitions become huge, and the stage
waits for one or two tasks while every other core is idle. In the Spark UI, it shows as a stage where the
max task duration is much higher than the median.

Fixes, from easiest to hardest:

1. **Let AQE handle it**: `spark.sql.adaptive.skewJoin.enabled=true` (on by default with AQE) splits skewed
   partitions in sort-merge joins.
2. **Broadcast** the other side if it's small enough.
3. **Filter or handle the hot key separately**, for example `NULL` keys that all go to one partition.
4. **Salting**: add a random number to the key on the big side, replicate the small side once per salt
   value, join, then aggregate the result.

## Data locality

Spark tries to run each task **where its data already is**, to avoid moving it over the network. From best to
worst, the locality levels are `PROCESS_LOCAL` (data cached in the same executor), `NODE_LOCAL` (same
machine, for example an HDFS block on local disk), `RACK_LOCAL` and `ANY`.

If no core is free at the best level, Spark waits a bit (`spark.locality.wait`, 3 s by default) before
accepting a worse one.

With cloud object storage such as S3, there is no locality: every read goes over the network anyway, so this
setting matters mostly for HDFS clusters and cached data.
