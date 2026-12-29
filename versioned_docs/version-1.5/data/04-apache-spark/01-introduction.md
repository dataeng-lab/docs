---
title: Introduction to Spark
---

# Introduction to Apache Spark

**Apache Spark** is a distributed engine for processing large datasets. You write what looks like ordinary
code over a table, and Spark splits that work across many machines, runs it in parallel and recovers if a
machine fails.

The same engine covers batch jobs (SQL and DataFrames), streaming (Structured Streaming) and machine learning
(MLlib), with APIs in Python, Scala, Java, SQL and R.

## Why Spark exists

Before Spark, the standard for big data processing was **Hadoop MapReduce**. MapReduce works, but every step
reads its input from disk ([HDFS](../02-storage/01-hdfs.md)) and writes its output back to disk. A job made
of ten steps reads and writes the data ten times.

That is very slow for two common kinds of work:

- **Iterative algorithms**, such as machine learning, which go over the same data many times.
- **Interactive analysis**, where an analyst runs query after query on the same dataset.

Spark keeps intermediate results **in memory** where it can, and plans a whole chain of steps together
instead of running them one at a time. For iterative and interactive workloads, this makes Spark one to two
orders of magnitude faster than MapReduce.

Spark kept what made MapReduce good: it scales out horizontally, runs code close to the data (**data
locality**) and survives machine failures.

## RDDs and DataFrames

Spark has two main ways to represent data.

| | RDD | DataFrame / Dataset |
|---|---|---|
| **What it is** | A distributed collection of arbitrary objects | A distributed table with named, typed columns |
| **Introduced** | Spark 1.0 (the original API) | Spark 1.3 / 1.6 |
| **Optimization** | None: Spark runs your functions as written | Optimized by the Catalyst optimizer |
| **When to use** | Rarely: very low-level control or unstructured data | Almost always |

An **RDD (Resilient Distributed Dataset)** is the foundation everything else is built on. It is:

- **Distributed**: split into partitions spread across the cluster.
- **Immutable**: you never modify an RDD; each transformation creates a new one.
- **Resilient**: if a partition is lost, Spark can rebuild it (see below).

In practice, you use **DataFrames** (or Spark SQL, which is the same thing). Because Spark knows the schema
and sees the whole query, it can optimize it far better than code written against RDDs.

```python
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("orders").getOrCreate()

orders = spark.read.parquet("s3://bucket/orders/")

daily_revenue = (
    orders
    .filter(F.col("status") == "PAID")
    .groupBy("order_date")
    .agg(F.sum("amount").alias("revenue"))
)

daily_revenue.write.mode("overwrite").parquet("s3://bucket/daily_revenue/")
```

## Lazy evaluation

Spark operations come in two kinds:

- **Transformations** (`filter`, `select`, `groupBy`, `join`) describe a new dataset. They return immediately
  and compute nothing.
- **Actions** (`count`, `collect`, `show`, `write`) ask for a result. Only then does Spark run anything.

In the example above, nothing happens until `write`. This is **lazy evaluation**, and it is what lets Spark
optimize: by the time an action is called, Spark sees the whole chain and can, for example, push the
`filter` down into the Parquet reader so it skips data it doesn't need. See
[Execution and Query Plans](./03-execution-and-plans.md).

## Fault tolerance through lineage

Spark doesn't make copies of your intermediate data to protect it. Instead, it remembers **how** each dataset
was built: the chain of transformations from the source, called the **lineage** (a DAG, directed acyclic
graph).

If an executor dies and a partition is lost, Spark replays the lineage for that partition only, from the
source or from the last shuffle output. This works because transformations are deterministic and data is
immutable: running the same steps on the same input gives the same result.

:::tip
Very long lineages (for example, an iterative algorithm with hundreds of steps) make recovery expensive.
`df.checkpoint()` writes the data to reliable storage and cuts the lineage at that point.
:::

## Where to go next

- [Architecture](./02-architecture.md): driver, executors and how a job is split into tasks.
- [Partitioning, Shuffle and Joins](./04-partitioning-shuffle-joins.md): where most performance problems
  come from.
