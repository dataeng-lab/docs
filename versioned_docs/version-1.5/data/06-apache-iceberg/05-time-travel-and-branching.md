---
title: Time Travel and Branching
---

# Time Travel and Branching

Every commit to an Iceberg table creates a new **snapshot**: a complete, immutable view of the table at that
moment. Old snapshots are not deleted when a new one is created; they stay until you expire them. Because
of this, you can:

- **query the table as it was** at an earlier time (time travel),
- **roll the table back** to an earlier state after a bad write,
- **create branches and tags**, like in Git, to isolate work or mark important versions.

## Listing snapshots

The `snapshots` and `history` metadata tables show what is available:

```sql
SELECT committed_at, snapshot_id, operation, summary['added-records'] AS added
FROM db.orders.snapshots
ORDER BY committed_at;
```

See [Metadata Tables](./07-metadata-tables.md) for the full list of columns.

## Time travel queries

You can read a past state by **timestamp** or by **snapshot id**:

```sql
-- The table as it was at that moment
SELECT * FROM db.orders TIMESTAMP AS OF '2024-03-07 20:45:08';

-- A precise snapshot
SELECT * FROM db.orders VERSION AS OF 8333017788700497002;
```

With a timestamp, Iceberg uses the **latest snapshot committed at or before** that time. If the table has
no snapshot that old (it was created later, or old snapshots were expired), the query fails with an error
such as `Cannot find a snapshot older than ...`.

With the DataFrame API:

```python
df = (spark.read
      .option("as-of-timestamp", "1709844308000")   # milliseconds since epoch
      .table("db.orders"))
```

Common uses:

- **Reproducing a report or a model** exactly as it was computed on a given day.
- **Debugging**: comparing the table before and after a suspicious job.
- **Auditing**: showing what the data looked like at a point in time.

:::note
Time travel is limited by snapshot expiration. If snapshots older than 7 days are expired, you can't travel
back more than 7 days. Choose the retention according to how far back you need to go. See
[Maintenance and Optimization](./06-maintenance-and-optimization.md).
:::

## Rolling back

If a job writes bad data, you don't need to restore a backup. Point the table back to the last good
snapshot:

```sql
-- Find the last good snapshot
SELECT made_current_at, snapshot_id, is_current_ancestor
FROM db.orders.history;

-- Make it current again
CALL catalog.system.rollback_to_snapshot('db.orders', 8333017788700497002);

-- or by time
CALL catalog.system.rollback_to_timestamp('db.orders', TIMESTAMP '2024-03-07 20:00:00');
```

Rollback is instant: it only changes which snapshot is current. No data is copied. The bad snapshot still
exists (and is still readable with time travel) until it is expired.

## Branches and tags

A **ref** is a name that points to a snapshot. There are two kinds:

| | Branch | Tag |
|---|---|---|
| **Moves?** | Yes: each commit to the branch moves it forward | No: always points to the same snapshot |
| **Use it for** | Isolated work: testing, staging, validation | Marking a version: end of month, model training set |

Every table has one branch by default, called **`main`**. Normal reads and writes go to `main`.

### Tags: keep an important version

```sql
-- Keep the end-of-year state for one year, even if older snapshots are expired
ALTER TABLE db.orders CREATE TAG `eoy_2024` AS OF VERSION 8333017788700497002 RETAIN 365 DAYS;

SELECT * FROM db.orders VERSION AS OF 'eoy_2024';
```

A tagged snapshot is protected from snapshot expiration for as long as the tag is retained.

### Branches: write-audit-publish

Branches allow a pattern called **write-audit-publish (WAP)**: write new data to a branch, check it, then
publish it to `main` only if it passes.

```sql
-- 1. Create a branch from the current state
ALTER TABLE db.orders CREATE BRANCH `etl_2024_03_08`;

-- 2. Write to the branch. Readers of main see nothing yet.
INSERT INTO db.orders.branch_etl_2024_03_08 SELECT * FROM staging.new_orders;

-- 3. Audit the branch
SELECT count(*), sum(amount)
FROM db.orders VERSION AS OF 'etl_2024_03_08'
WHERE amount < 0;

-- 4a. If it is good, move main to the branch's snapshot
CALL catalog.system.fast_forward('db.orders', 'main', 'etl_2024_03_08');

-- 4b. Either way, drop the branch afterwards
ALTER TABLE db.orders DROP BRANCH `etl_2024_03_08`;
```

Consumers of `main` only ever see validated data, and a failed load leaves `main` untouched.

## Retention settings

Table properties and per-ref settings control how long snapshots stay around:

| Setting | Meaning |
|---|---|
| `history.expire.max-snapshot-age-ms` | Snapshots older than this can be expired (default 5 days). |
| `history.expire.min-snapshots-to-keep` | Always keep at least this many snapshots (default 1). |
| `RETAIN n DAYS` on a tag or branch | Protects that ref's snapshots for that long. |

These settings are applied when you run `expire_snapshots`. Nothing is deleted automatically.
