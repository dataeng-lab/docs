---
title: Partitioning
---

# Partitioning

**Partitioning** splits a table's data into groups of files based on the value of one or more columns, for
example one group per day. When a query filters on that column, the engine reads only the matching groups
and skips the rest. On large tables, this is often the difference between scanning a few gigabytes and
scanning terabytes.

Iceberg improves on classic Hive partitioning in two ways: **hidden partitioning** and **partition
evolution**.

## The problem with Hive-style partitioning

In Hive, a partition is a real column, and a directory:

```sql
-- Hive: the partition column must be filled in by the writer
INSERT INTO orders PARTITION (order_day = '2024-03-01') SELECT ...;

-- and the reader must filter on it explicitly
SELECT * FROM orders WHERE order_day = '2024-03-01';
```

This causes recurring bugs:

- The writer must compute `order_day` from `order_ts` correctly, every time. A wrong time zone or format
  silently puts rows in the wrong partition.
- A reader who filters on `order_ts` instead of `order_day` gets **no pruning** and scans the whole table,
  even though the filter means the same thing.
- Users have to know how the table is physically organized to write fast queries.

## Hidden partitioning

In Iceberg, you declare partitioning as a **transform of a normal column**. Iceberg computes the partition
values itself, and keeps them in the metadata only. There is no extra column for users to fill in or filter
on.

```sql
CREATE TABLE db.orders (
  order_id    BIGINT,
  customer_id BIGINT,
  order_ts    TIMESTAMP,
  amount      DECIMAL(10, 2)
)
USING iceberg
PARTITIONED BY (days(order_ts), bucket(16, customer_id));
```

Now writers just insert rows, and readers filter on the real column:

```sql
SELECT * FROM db.orders
WHERE order_ts >= TIMESTAMP '2024-03-01 00:00:00'
  AND order_ts <  TIMESTAMP '2024-03-02 00:00:00';
```

Iceberg knows that `order_ts` is partitioned by day, so it translates the filter into a partition filter and
prunes automatically. The partitioning is "hidden": it is a performance detail, not something queries
depend on.

### Available transforms

| Transform | Example | Groups rows by |
|---|---|---|
| `identity` | `PARTITIONED BY (country)` | The exact value. Fine for low-cardinality columns. |
| `years`, `months`, `days`, `hours` | `days(order_ts)` | Period of a date or timestamp. |
| `bucket(N, col)` | `bucket(16, customer_id)` | A hash of the value, into N buckets. Spreads high-cardinality keys evenly. |
| `truncate(W, col)` | `truncate(4, zip_code)` | The first W characters of a string, or the value rounded down to a multiple of W for numbers. |

## Choosing a partitioning

- **Partition by what queries filter on.** Usually time (`days` or `months`), sometimes a tenant or region.
- **Avoid too many small partitions.** Partitioning by `hours` on a table that receives a few megabytes per
  hour creates thousands of tiny files. Aim for partitions of at least a few hundred megabytes, ideally
  several data files of 128 MB to 512 MB each.
- **Don't partition small tables.** Under a few gigabytes, file-level statistics already give good pruning.
- **Use `bucket` for high-cardinality keys** you join or filter on (user id, customer id), never `identity`.
- **Use sorting for the rest.** A sort order clusters similar values into fewer files, so min/max
  statistics can skip files inside a partition:

```sql
ALTER TABLE db.orders WRITE ORDERED BY customer_id, order_ts;
```

## Partition evolution

Data grows and query patterns change. A table partitioned by `months` when it was small may need `days` a
year later. In Hive, changing this means rewriting the entire table.

In Iceberg, you change the **partition spec** in metadata:

```sql
ALTER TABLE db.orders REPLACE PARTITION FIELD months(order_ts) WITH days(order_ts);

-- or add / remove fields
ALTER TABLE db.orders ADD PARTITION FIELD bucket(16, customer_id);
ALTER TABLE db.orders DROP PARTITION FIELD bucket(16, customer_id);
```

What happens:

- **Existing files keep the old spec.** They are not rewritten. Each data file records which spec it was
  written with.
- **New writes use the new spec.**
- **Queries work across both.** The engine plans each group of files with the spec it was written under,
  so a filter on `order_ts` prunes both the old monthly files and the new daily files.

If you want the old data laid out with the new spec too, rewrite it with compaction (see
[Maintenance and Optimization](./06-maintenance-and-optimization.md)). This is optional, and can be done
gradually, partition by partition.

:::tip
Because partitions are hidden, queries never need to change when the partitioning changes. This is the real
benefit of hidden partitioning: the physical layout can be tuned without breaking anyone.
:::
