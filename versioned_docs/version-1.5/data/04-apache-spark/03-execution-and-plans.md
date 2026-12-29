---
title: Execution and Query Plans
---

# Execution and Query Plans

When you call an action, Spark doesn't run your code line by line. It turns the whole chain of
transformations into a plan, optimizes it, and only then runs it. Understanding this process explains most of
what Spark does "behind your back".

## Transformations: narrow and wide

A transformation creates a new dataset from an existing one. There are two kinds, and the difference is the
single most important idea for Spark performance.

| | Narrow | Wide |
|---|---|---|
| **Each output partition depends on** | One input partition | Many input partitions |
| **Data movement** | None: runs where the data is | A **shuffle** across the network |
| **Examples** | `select`, `filter`, `withColumn`, `map`, `union` | `groupBy`, `join`, `distinct`, `orderBy`, `repartition` |
| **Cost** | Cheap | Expensive |

Narrow transformations are chained together in one stage and run as a single pass over each partition. Every
wide transformation ends a stage and starts a new one. See
[Partitioning, Shuffle and Joins](./04-partitioning-shuffle-joins.md).

## Actions

An action triggers execution and returns a result. They fall into three groups:

- **Display**: `show()`, and `explain()` (which prints the plan but runs nothing).
- **Return data to the driver**: `collect()`, `count()`, `take(n)`, `first()`.
- **Write to storage**: `df.write...save()`, `saveAsTable()`.

## From code to execution: the Catalyst optimizer

DataFrame and SQL queries go through **Catalyst**, Spark's query optimizer, in four steps:

```text
Your code / SQL
   │
   ▼
1. Unresolved logical plan   what you asked for; names not yet checked
   │  (analysis: look up tables and columns in the catalog)
   ▼
2. Analyzed logical plan     columns, types and tables resolved
   │  (optimization: rule-based rewrites)
   ▼
3. Optimized logical plan    same result, less work
   │  (planning: choose physical operators)
   ▼
4. Physical plan             how to run it: which join algorithm, which scan
   │  (code generation)
   ▼
   Tasks running on executors
```

1. **Parsing**: Spark checks the syntax and builds an *unresolved* plan. It doesn't yet know if column
   `amount` exists.
2. **Analysis**: using the **catalog**, Spark resolves table and column names and their types. A typo in a
   column name fails here, with an `AnalysisException`.
3. **Logical optimization**: Spark applies rules that change the plan without changing the result:
   - **Predicate pushdown**: move filters as close to the source as possible, ideally into the Parquet or
     JDBC reader, so less data is read.
   - **Column pruning**: read only the columns the query uses.
   - **Constant folding**, combining consecutive filters or projections, and similar rewrites.
4. **Physical planning**: Spark picks concrete algorithms, such as a broadcast join or a sort-merge join,
   using size estimates. The result is then compiled to JVM bytecode (**whole-stage code generation**) so
   several operators run as one tight loop.

:::note
This optimization only applies to DataFrames and SQL. Python UDFs and RDD code are black boxes to Catalyst:
it can't push filters through them or prune columns inside them. Prefer built-in functions from
`pyspark.sql.functions` over UDFs whenever possible.
:::

## Reading a plan with explain()

`explain()` shows what Spark will actually do. Read physical plans **from the bottom up**.

```python
orders.filter(F.col("status") == "PAID").groupBy("country").count().explain()
```

```text
== Physical Plan ==
AdaptiveSparkPlan isFinalPlan=false
+- HashAggregate(keys=[country], functions=[count(1)])
   +- Exchange hashpartitioning(country, 200)
      +- HashAggregate(keys=[country], functions=[partial_count(1)])
         +- Project [country]
            +- Filter (status = PAID)
               +- FileScan parquet [status,country]
                    PushedFilters: [EqualTo(status,PAID)], ReadSchema: struct...
```

What to look for:

- `PushedFilters` on the scan: the filter was pushed into the file reader. Good.
- `ReadSchema` with only the needed columns: column pruning worked.
- `Exchange`: a **shuffle**. Each one is a stage boundary and a potential bottleneck.
- `partial_count` before the `Exchange`: Spark aggregates locally first, so less data is shuffled.
- The join operator: `BroadcastHashJoin` (cheap) or `SortMergeJoin` (shuffles both sides).

`explain("formatted")` gives a more readable layout, and `explain("cost")` adds size estimates.

## Adaptive Query Execution (AQE)

The physical plan is chosen **before** the job runs, based on estimates that are often wrong. **Adaptive
Query Execution**, enabled by default since Spark 3.2 (`spark.sql.adaptive.enabled=true`), re-optimizes the
plan **while the job runs**, using real statistics collected at each shuffle.

AQE does three main things:

- **Coalesces shuffle partitions**: if `spark.sql.shuffle.partitions=200` produces many tiny partitions, AQE
  merges them into fewer, reasonably sized ones.
- **Switches join strategies**: if one side of a join turns out to be small after filtering, AQE converts a
  sort-merge join into a broadcast join.
- **Handles skewed joins**: it splits oversized partitions into smaller ones so one task doesn't run for
  hours while the others are idle.

This is why `AdaptiveSparkPlan isFinalPlan=false` appears at the top of the plan: the final plan is only known
after execution. Look at the SQL tab of the Spark UI to see the plan that actually ran.

## Practical notes

- **Define schemas explicitly** for CSV and JSON in production. Schema inference reads the data an extra time
  and can guess types wrong.
- **JDBC pushdown**: when reading from a database, Spark pushes filters (and, in recent versions, some
  aggregations and limits) into the SQL query sent to the database, so less data crosses the network.
- `selectExpr("amount * 1.2 AS amount_with_vat")` lets you write SQL expressions inside the DataFrame API,
  which is handy for quick projections.
