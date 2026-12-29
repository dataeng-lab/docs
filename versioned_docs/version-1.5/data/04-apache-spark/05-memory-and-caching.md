---
title: Memory and Caching
---

# Memory and Caching

Out-of-memory errors and slow jobs that "spill to disk" are among the most common Spark problems. To fix
them, you need to know how an executor's memory is divided.

## How executor memory is divided

When you ask for `spark.executor.memory=8g`, the container your cluster manager starts is actually bigger,
and those 8 GB are themselves split into regions.

![Spark executor memory](./img/spark-memory.png)

### Outside the JVM heap

- **Memory overhead** (`spark.executor.memoryOverhead`): extra memory for everything that is not the JVM
  heap: JVM internals, thread stacks, network buffers and, importantly, **Python worker processes** in
  PySpark. The default is `max(384 MB, 10% of executor memory)`. The container size is
  `executor memory + overhead`.
- **Off-heap memory** (optional, `spark.memory.offHeap.enabled=true` and `spark.memory.offHeap.size`): memory
  Spark manages itself outside the heap, which the garbage collector never scans.

### Inside the JVM heap

| Region | Size | Used for |
|---|---|---|
| **Reserved memory** | Fixed 300 MB | Spark's internal objects |
| **Spark (unified) memory** | `spark.memory.fraction` (0.6) of the rest | Execution and storage, see below |
| **User memory** | The remaining 40% | Your own data structures, UDF objects, RDD metadata |

The **unified memory** is shared by two uses:

- **Execution memory**: temporary data for shuffles, joins, sorts and aggregations.
- **Storage memory**: cached DataFrames, broadcast variables.

`spark.memory.storageFraction` (0.5) sets the part of unified memory that storage is protected in. The
boundary is soft:

- If execution needs more memory, it can **evict cached blocks** beyond that protected part.
- Storage can use free execution memory, but **cannot evict execution data**.

When execution memory runs out, Spark **spills** data to local disk. The job keeps working, but slower. The
Spark UI shows "Spill (Memory)" and "Spill (Disk)" for each stage.

### Worked example

With `spark.executor.memory=8g` and default settings:

```text
Heap                  = 8192 MB
Reserved              =  300 MB
Usable                = 8192 - 300           = 7892 MB
Unified (execution
  + storage)          = 7892 * 0.6           ≈ 4735 MB
  of which protected
  storage             = 4735 * 0.5           ≈ 2368 MB
User memory           = 7892 * 0.4           ≈ 3157 MB
Overhead (off heap)   = max(384, 0.10 * 8192) ≈ 819 MB
Container requested   = 8192 + 819           ≈ 9 GB
```

Executor memory must be at least 1.5 times the reserved memory (450 MB), otherwise Spark refuses to start.

### Common memory errors

| Symptom | Likely cause | What to try |
|---|---|---|
| `java.lang.OutOfMemoryError` on the **driver** | `collect()`, `toPandas()` or broadcasting a big table | Don't bring large data to the driver; raise `spark.driver.memory` |
| `OutOfMemoryError` on an **executor** | Partitions too large, skew | More partitions, fix skew, more executor memory |
| Container killed by YARN or Kubernetes for exceeding memory limits | Overhead too small, often with PySpark or heavy native libraries | Raise `spark.executor.memoryOverhead` |
| Heavy spilling, long GC times | Too little execution memory per task | Fewer cores per executor, or more memory |

## Garbage collection

Executors are JVMs, so they pause for **garbage collection (GC)**. Long GC pauses show up in the Spark UI as
high "GC Time" for tasks. Usual remedies:

- Use DataFrames rather than RDDs of objects: DataFrames store data in a compact binary format (Tungsten)
  that creates far fewer Java objects.
- Avoid caching more than you need.
- Use the G1 garbage collector (the default from Java 9 onwards) for large heaps.
- Don't make executors huge: very large heaps (above ~64 GB) mean longer pauses. Several medium executors are
  usually better than one giant one.

## Caching and persisting

If you use the same DataFrame several times, Spark recomputes it from the source **every time**, because of
[lazy evaluation](./01-introduction.md#lazy-evaluation). Caching stores it after the first computation.

```python
customers = spark.read.parquet("s3://bucket/customers/").filter("active = true")
customers.cache()

customers.count()                          # computes and fills the cache
customers.groupBy("country").count().show()  # reads from the cache
customers.join(orders, "customer_id")        # reads from the cache

customers.unpersist()                      # free the memory when done
```

- `cache()` is `persist()` with the default storage level. For DataFrames this is `MEMORY_AND_DISK`; for
  RDDs it is `MEMORY_ONLY`.
- `persist(level)` lets you choose the storage level.
- Both are **lazy**: nothing is stored until an action runs.

| Storage level | Where | Notes |
|---|---|---|
| `MEMORY_ONLY` | Memory | Partitions that don't fit are recomputed when needed |
| `MEMORY_AND_DISK` | Memory, spilling to disk | Default for DataFrames |
| `DISK_ONLY` | Local disk | Saves memory, still avoids recomputing from the source |
| `..._2` variants (e.g. `MEMORY_AND_DISK_2`) | Replicated on two executors | Faster recovery, double the space |
| `OFF_HEAP` | Off-heap memory | Requires off-heap memory to be enabled |

When cache space runs out, Spark evicts the **least recently used** blocks.

### When to cache

Cache when:

- the same DataFrame is reused several times in the same job,
- it is expensive to compute (joins, wide transformations, slow sources),
- it is reasonably small compared with the memory available, such as a lookup table or a filtered subset.

Don't cache when the DataFrame is used only once, or when it is so large that caching evicts everything else.
And always `unpersist()` when you're done: forgotten caches take memory away from execution and cause spills.
