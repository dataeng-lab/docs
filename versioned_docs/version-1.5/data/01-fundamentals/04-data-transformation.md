---
title: Data Transformation
---

# Data Transformation

**Transformation** turns raw data into something useful: cleaning it, joining it with other data, aggregating
it, and reshaping it for the people and systems that consume it. Most transformations today are written in
SQL or with DataFrame APIs such as Spark, so understanding how queries run is the key to writing fast ones.

## The four families of SQL

| Family | Purpose | Examples |
|---|---|---|
| **DDL** (Data Definition Language) | Define structures | `CREATE TABLE`, `ALTER TABLE`, `DROP TABLE` |
| **DML** (Data Manipulation Language) | Read and change data | `SELECT`, `INSERT`, `UPDATE`, `DELETE`, `MERGE` |
| **DCL** (Data Control Language) | Manage permissions | `GRANT`, `REVOKE` |
| **TCL** (Transaction Control Language) | Manage transactions | `BEGIN`, `COMMIT`, `ROLLBACK` |

## What happens when you run a query

1. **The query is issued** to the engine.
2. **Parsing**: the engine checks the syntax and turns the SQL text into an internal tree.
3. **Analysis**: it checks that tables and columns exist and that types match, using the catalog.
4. **Planning and optimization**: the **query optimizer** decides *how* to run it.
5. **Execution**: the plan runs, often in parallel across many machines.
6. **Results are returned.**

### The query optimizer

SQL says *what* you want, not *how* to get it. The optimizer chooses the how. It considers table sizes,
available indexes or partitions, statistics on the data, and possible join orders, then picks the plan it
estimates to be cheapest.

Every engine has its own optimizer and makes different choices, so the same query can be fast on one engine
and slow on another. Learn to read your engine's execution plan (`EXPLAIN` in most databases, `.explain()` in
Spark). It shows what the engine actually does, which is the only reliable starting point for tuning.

## Making queries faster

### Read less data

The cheapest data is the data you never read.

- **Select only the columns you need.** With columnar formats like Parquet, unused columns are never read
  from disk. `SELECT *` defeats that.
- **Filter early and on partition columns.** A filter on `order_date` lets the engine skip every partition
  that doesn't match (**partition pruning**).
- **Use table formats with file statistics** (Iceberg, Delta Lake), so the engine can skip files whose
  min/max values can't match the filter.

### Be careful with joins

Joins are usually the most expensive part of a query, because matching rows often means moving data between
machines.

| Join | Returns |
|---|---|
| `INNER JOIN` | Only rows with a match on both sides |
| `LEFT JOIN` | All rows from the left table, with matches from the right (or nulls) |
| `FULL OUTER JOIN` | All rows from both sides |
| `CROSS JOIN` | Every combination of rows. Rarely what you want on large tables. |

Tips:

- **Join on simple keys.** Complex conditions (functions, ranges, `OR`) prevent efficient join algorithms and
  can consume a lot of compute.
- **Watch for row explosion.** Joining on a key that isn't unique multiplies rows. Check the row count before
  and after.
- **Pre-join data** that is always queried together, so the cost is paid once at write time instead of on
  every read.
- **Filter and aggregate before joining** to shrink both sides.

### Keep queries readable

Use **CTEs** (`WITH ... AS`) instead of deeply nested subqueries. They don't make the query faster by
themselves, but they make it much easier to understand, test and optimize step by step.

```sql
WITH daily_orders AS (
    SELECT customer_id, order_date, SUM(amount) AS total
    FROM orders
    WHERE order_date >= DATE '2026-01-01'
    GROUP BY customer_id, order_date
)
SELECT c.country, d.order_date, SUM(d.total) AS revenue
FROM daily_orders d
JOIN customers c ON c.customer_id = d.customer_id
GROUP BY c.country, d.order_date;
```

### Avoid recomputing the same thing

If many queries compute the same expensive aggregate, store it once in a table or a **materialized view**
and let consumers read that.

## Batch vs streaming transformations

- **Batch** transformations process a bounded dataset (yesterday's orders) and produce a complete result.
  Easy to rerun and reason about.
- **Streaming** transformations process data continuously as it arrives. They must handle late and
  out-of-order events and keep state between events. See
  [Structured Streaming](../04-apache-spark/07-structured-streaming.md) and
  [Kafka Streams](../05-apache-kafka/05-kafka-streams.md).

Whatever the mode, make transformations **idempotent** (rerunning them gives the same result) and
**deterministic**, so failures can be fixed by simply running the job again.
