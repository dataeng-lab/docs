---
title: Tuning
---

# Tuning Spark Jobs

Tuning is about giving each task enough resources, keeping all cores busy, and moving as little data as
possible. Before changing any setting, look at the Spark UI: find the slowest stage, then check for spills,
skew, GC time and the amount of shuffled data. Change one thing at a time.

:::tip Start here
On Spark 3.x, many old tuning tricks are now handled by
[Adaptive Query Execution](./03-execution-and-plans.md#adaptive-query-execution-aqe). Make sure it is on
(it is by default since 3.2) before tuning partitions and joins by hand.
:::

## Sizing executors

Three settings decide how a cluster's resources are split:

| Setting | `spark-submit` flag | Meaning |
|---|---|---|
| `spark.executor.cores` | `--executor-cores` | Concurrent tasks per executor |
| `spark.executor.memory` | `--executor-memory` | JVM heap per executor |
| `spark.executor.instances` | `--num-executors` | Number of executors (when dynamic allocation is off) |

**Cores per executor** is a trade-off:

- **Too many** (for example one executor with 16 cores per node): many tasks share one JVM, GC pauses get
  longer and, on HDFS, throughput suffers.
- **Too few** (one core per executor): many tiny JVMs, more memory wasted on overhead, broadcast variables
  copied into each one, and no sharing of cached data between tasks.

**About 5 cores per executor** is a common, well-tested starting point.

### Worked example

A cluster of **6 nodes**, each with **16 cores** and **64 GB of RAM**, on YARN:

1. **Leave resources for the OS and Hadoop daemons**: 1 core and 1 GB per node.
   That leaves 15 cores and 63 GB per node.
2. **Executors per node**: 15 cores / 5 cores per executor = **3 executors per node**.
3. **Total executors**: 6 nodes x 3 = 18. Keep one slot for the YARN Application Master (which hosts the
   driver in cluster mode): **17 executors**.
4. **Memory per executor**: 63 GB / 3 = 21 GB per container. That container must hold the heap **plus** the
   overhead, which defaults to 10% of the heap:

   ```text
   heap + max(384 MB, 0.10 * heap) = 21 GB
   heap * 1.10                     = 21 GB
   heap                            ≈ 19 GB
   ```

Result:

```bash
spark-submit \
  --num-executors 17 \
  --executor-cores 5 \
  --executor-memory 19g \
  my_job.py
```

For PySpark jobs that use pandas UDFs or heavy Python libraries, raise `spark.executor.memoryOverhead`
explicitly, since Python processes live outside the heap.

## Dynamic allocation

With **dynamic allocation**, Spark adds executors when tasks are waiting and removes executors that have been
idle for a while. It is a good default on shared clusters: a job takes what it needs, and gives it back.

```properties
spark.dynamicAllocation.enabled=true
spark.dynamicAllocation.minExecutors=2
spark.dynamicAllocation.maxExecutors=50
spark.dynamicAllocation.executorIdleTimeout=60s
```

Removing an executor would lose the shuffle files it wrote, so dynamic allocation needs either the
**external shuffle service** (YARN, Standalone) or `spark.dynamicAllocation.shuffleTracking.enabled=true`
(Kubernetes).

## Partitions

See [Partitioning, Shuffle and Joins](./04-partitioning-shuffle-joins.md) for details. In short:

- Aim for 100 to 200 MB per partition and at least 2 to 3 times as many partitions as cores.
- Set `spark.sql.shuffle.partitions` to match your data. The default of 200 is too low for terabytes and too
  high for megabytes. With AQE, set it generously and let Spark coalesce.
- Use `coalesce()` rather than `repartition()` to reduce partitions before writing, since it avoids a shuffle.

## Joins

- Broadcast small tables: raise `spark.sql.autoBroadcastJoinThreshold` (default 10 MB) if your dimension
  tables are slightly bigger, or use `broadcast()` explicitly.
- Bucket large tables that are joined repeatedly on the same key.
- Fix skew (AQE skew join, salting).

## Serialization

Spark serializes data when it shuffles it, caches it in serialized form, or sends it over the network.

- **DataFrames** use Spark's own compact binary format (Tungsten) and don't depend on this setting much.
- **RDDs** and some internal objects use the configured serializer. The default, Java serialization, is slow
  and verbose. **Kryo** is typically several times faster and more compact:

```properties
spark.serializer=org.apache.spark.serializer.KryoSerializer
spark.kryoserializer.buffer.max=128m
```

For best results with Kryo, register your classes with `spark.kryo.classesToRegister`; otherwise Kryo writes
the full class name with every object.

## Shuffle and disk I/O

Disk access is several orders of magnitude slower than memory, and shuffles write to disk. Settings worth
knowing:

| Setting | Default | Effect |
|---|---|---|
| `spark.shuffle.compress` | `true` | Compress shuffle output |
| `spark.shuffle.spill.compress` | `true` | Compress data spilled during shuffles |
| `spark.io.compression.codec` | `lz4` | Codec for shuffle and spill data (`zstd` gives smaller files for some CPU) |
| `spark.shuffle.file.buffer` | `32k` | Buffer per shuffle file writer; raising it (e.g. `1m`) means fewer disk writes |
| `spark.io.compression.lz4.blockSize` | `32k` | Larger blocks can reduce shuffle size |

:::note
Older material mentions `spark.shuffle.manager` with `hash` or `tungsten-sort`. Since Spark 2.0 there is only
the sort-based shuffle, so there is nothing to choose there.
:::

Fast local disks (NVMe SSDs) for `spark.local.dir` make a big difference for shuffle-heavy jobs.

## Caching

- Cache DataFrames that are reused and expensive to compute; unpersist them when done.
- Don't cache everything: unused caches take memory away from execution and cause spills.

See [Memory and Caching](./05-memory-and-caching.md).

## Input and output files

- **Use a columnar format.** [Parquet](../03-file-formats/01-parquet.md) (or ORC) lets Spark read only the
  needed columns and skip row groups using statistics. Compress it with **Snappy** (Spark's default, fast)
  or **ZSTD** (smaller files, still fast to read). GZIP compresses well but is slow to write and read.
- **Avoid small files.** Thousands of files of a few KB each make listing and opening files the bottleneck.
  Use `coalesce()` before writing, set `spark.sql.files.maxRecordsPerFile`, or compact tables regularly
  (table formats like Iceberg and Delta have built-in compaction).
- **Partition the output** on the columns you filter on most (often a date), so readers skip whole folders.

## Quick checklist

1. AQE is enabled.
2. No `collect()` or `toPandas()` on large data.
3. Input in Parquet/ORC, with filters that get pushed down (check `explain()`).
4. Partition sizes around 100 to 200 MB; no huge skew in task durations.
5. Small tables broadcast; no unnecessary shuffles.
6. No significant spill; GC time below ~10% of task time.
7. Output files reasonably sized (hundreds of MB, not KB).

## Further reading

- [Tuning Spark (official guide)](https://spark.apache.org/docs/latest/tuning.html)
- [Best practices for managing memory for Spark on Amazon EMR](https://aws.amazon.com/blogs/big-data/best-practices-for-successfully-managing-memory-for-apache-spark-applications-on-amazon-emr/)
