---
title: Maintenance and Optimization
---

# Maintenance and Optimization

An Iceberg table doesn't clean up after itself. Every commit adds files, and nothing is removed
automatically. Left alone, a busy table ends up with thousands of small data files, piles of delete files,
too many manifests and years of snapshots. Queries slow down and storage costs grow.

Keeping a table healthy comes down to a few regular jobs, plus some write settings that avoid creating the
problem in the first place.

| Problem | Fix |
|---|---|
| Too many small data files | Compaction (`rewrite_data_files`) |
| Too many delete files (MOR tables) | Compaction (`rewrite_data_files`, `rewrite_position_delete_files`) |
| Too many small manifests | `rewrite_manifests` |
| Old snapshots keeping unused files alive | `expire_snapshots` |
| Files left behind by failed jobs | `remove_orphan_files` |
| Rows with similar values scattered across files | Sort order or z-order compaction |

All procedures below are run from Spark with `CALL <catalog>.system.<procedure>(...)`.

## Compaction

Each commit writes at least one new data file. A streaming job committing every minute, or many small batch
inserts, produce lots of small files. Every file has a cost at read time: it must be opened, its footer
read, and it must be planned. Thousands of 1 MB files are much slower to read than a few 512 MB files with
the same data.

**Compaction** rewrites many small files into fewer large ones, in a new snapshot. Readers aren't affected
while it runs.

```sql
-- Default: bin-pack small files into files of the target size
CALL catalog.system.rewrite_data_files(table => 'db.orders');

-- Only recent partitions, to keep the job short
CALL catalog.system.rewrite_data_files(
  table   => 'db.orders',
  where   => 'order_ts >= TIMESTAMP ''2024-03-01 00:00:00''',
  options => map('target-file-size-bytes', '536870912', 'min-input-files', '5')
);
```

### Strategies

| Strategy | What it does | When to use it |
|---|---|---|
| `binpack` (default) | Combines small files, without reordering rows | The cheapest option. Fixes small files. |
| `sort` | Rewrites files sorted by the table's sort order, or a given one | Queries filter on one or two columns |
| `sort` with `zorder(...)` | Interleaves several columns so that each one stays fairly clustered | Queries filter on different columns, in any combination |

```sql
CALL catalog.system.rewrite_data_files(
  table      => 'db.orders',
  strategy   => 'sort',
  sort_order => 'zorder(customer_id, product_id)'
);
```

**Why sorting helps**: if files are sorted by `customer_id`, each file covers a narrow range of customers,
so the min/max statistics let the engine skip almost every file for `WHERE customer_id = 42`. Without
sorting, every file contains every range of customers, and nothing can be skipped.

Compaction also merges delete files into the data files on merge-on-read tables, which brings read
performance back. Use `options => map('delete-file-threshold', '2')` to rewrite any file that has at least
two delete files attached.

:::tip
Run compaction on a schedule, for example every night on yesterday's partitions. For streaming tables,
compacting only recent partitions keeps the job short.
:::

## Rewriting manifests

Each commit also adds a manifest. After many small commits, a table can have thousands of tiny manifests,
and query planning slows down because the engine has to read them all.

`rewrite_manifests` regroups them into fewer, larger manifests, clustered by partition, so the engine can
skip more of them:

```sql
CALL catalog.system.rewrite_manifests('db.orders');

-- On very large tables, avoid caching all manifests in Spark memory during the rewrite
CALL catalog.system.rewrite_manifests(table => 'db.orders', use_caching => false);
```

## Expiring snapshots

Compaction and updates replace files, but the old files are still referenced by old snapshots, so they
can't be deleted. Your storage holds every version of the table until those snapshots are expired.

`expire_snapshots` removes old snapshots and deletes the data and metadata files that **no remaining
snapshot** references:

```sql
-- Expire snapshots older than 7 days, but always keep the last 10
CALL catalog.system.expire_snapshots(
  table       => 'db.orders',
  older_than  => TIMESTAMP '2024-03-01 00:00:00',
  retain_last => 10
);
```

Without arguments, the procedure uses the table properties `history.expire.max-snapshot-age-ms` (default 5
days) and `history.expire.min-snapshots-to-keep` (default 1). Snapshots referenced by a branch or a tag are
kept according to that ref's retention.

:::note
Expiring snapshots limits time travel: you can't go back further than the oldest remaining snapshot. Choose
a retention that matches your recovery and audit needs. See
[Time Travel and Branching](./05-time-travel-and-branching.md).
:::

Also limit how many old metadata files are kept, since each commit creates one:

```sql
ALTER TABLE db.orders SET TBLPROPERTIES (
  'write.metadata.delete-after-commit.enabled' = 'true',
  'write.metadata.previous-versions-max'       = '50'
);
```

## Removing orphan files

An **orphan file** is a file in the table's directory that no metadata references at all. They appear when
a job fails after writing data files but before committing, or when a delete during snapshot expiration
fails.

`expire_snapshots` can't clean them up, because Iceberg never knew about them. `remove_orphan_files` lists
every file under the table location and deletes those that no snapshot references:

```sql
-- Preview first
CALL catalog.system.remove_orphan_files(table => 'db.orders', dry_run => true);

CALL catalog.system.remove_orphan_files(
  table      => 'db.orders',
  older_than => TIMESTAMP '2024-03-05 00:00:00'
);
```

:::danger
Only remove files older than the longest running write job (the default is 3 days). A younger file may
belong to a write that hasn't committed yet, and deleting it would corrupt that write. Listing the whole
table location is also expensive, so run this rarely, for example weekly, during quiet hours.
:::

## Write settings that prevent problems

### Distribution mode

When Spark writes to a partitioned table, each task may receive rows for many partitions. If each task
writes one file per partition it sees, 200 tasks and 100 partitions can produce 20,000 small files in one
commit.

`write.distribution-mode` tells Spark to shuffle rows before writing, so that each partition is written by
few tasks:

| Mode | Behavior | Use it when |
|---|---|---|
| `none` | No shuffle. Fastest write, but can create many small files. | Data already arrives clustered by partition. |
| `hash` | Shuffles rows by partition value. | Most partitioned tables. The usual default. |
| `range` | Shuffles and sorts by partition and sort order. | The table has a sort order and you want sorted files. |

```sql
ALTER TABLE db.orders SET TBLPROPERTIES ('write.distribution-mode' = 'hash');
```

### Target file size

`write.target-file-size-bytes` (default 512 MB) sets the size writers aim for. Smaller files help when there
are many concurrent readers and little data per query. Larger files help big scans.

### Metrics collection

Iceberg stores column statistics in the manifests for every data file. For wide tables (hundreds of columns),
these statistics make manifests large and planning slow. You can choose which columns get which level of
detail:

| Mode | What is stored |
|---|---|
| `none` | No statistics. |
| `counts` | Value counts, null counts and NaN counts only. |
| `truncate(N)` | Counts, plus min/max bounds truncated to N characters. The default is `truncate(16)`. |
| `full` | Counts and full min/max values. |

```sql
ALTER TABLE db.orders SET TBLPROPERTIES (
  'write.metadata.metrics.default'                    = 'truncate(16)',
  'write.metadata.metrics.column.customer_id'         = 'full',
  'write.metadata.metrics.column.raw_payload'         = 'none'
);
```

Keep full statistics on columns that are used in filters. Turn them off for large text or JSON columns that
are never filtered on.

### Object storage layout

By default, data files are written under the partition path, such as `data/order_ts_day=2024-03-01/`. On S3,
requests are rate-limited **per key prefix**, so a busy table writing everything under the same prefixes can
get throttled.

Enabling the object storage layout adds a hash to each file's path, spreading files across many prefixes:

```sql
ALTER TABLE db.orders SET TBLPROPERTIES ('write.object-storage.enabled' = 'true');
```

This is safe because Iceberg finds files through metadata, never by listing directories, so the physical
path doesn't matter to readers.

## A typical maintenance schedule

| Frequency | Job |
|---|---|
| Hourly to daily | `rewrite_data_files` on recent partitions (more often for streaming tables) |
| Daily | `expire_snapshots` |
| Weekly | `rewrite_manifests` |
| Weekly to monthly | `remove_orphan_files` |

Some managed catalogs (AWS Glue, S3 Tables, Snowflake, Databricks, and others) can run these jobs for you.
Check what your platform does before scheduling your own.
