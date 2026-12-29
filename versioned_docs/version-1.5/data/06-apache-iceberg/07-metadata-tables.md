---
title: Metadata Tables
---

# Metadata Tables

Everything Iceberg knows about a table (its snapshots, files, manifests and partitions) can be queried with
plain SQL through **metadata tables**. You read them by adding a suffix to the table name:

```sql
SELECT * FROM db.orders.snapshots;
SELECT * FROM db.orders.files;
```

They are the main tool for running Iceberg tables in production: finding small files, checking partition
sizes, finding the snapshot to roll back to, or understanding what a job actually wrote.

| Table | Answers the question |
|---|---|
| [`history`](#history) | Which snapshot was current, and when? |
| [`snapshots`](#snapshots) | What did each commit do? |
| [`metadata_log_entries`](#metadata_log_entries) | Which metadata files were created, and when? |
| [`refs`](#refs) | Which branches and tags exist? |
| [`files`](#files) | Which data and delete files make up the current table? |
| [`manifests`](#manifests) | Which manifests make up the current snapshot? |
| [`partitions`](#partitions) | How much data is in each partition? |
| [`entries`](#entries) | Which files were added or removed by each snapshot? |
| [`all_data_files`, `all_manifests`](#all_-tables) | Same as `files` and `manifests`, across all snapshots |

## history

The timeline of the table: one row each time the current snapshot changed.

| Column | Meaning |
|---|---|
| `made_current_at` | When this snapshot became the current one. |
| `snapshot_id` | The snapshot's id. |
| `parent_id` | The snapshot it was built on. Following parents gives the table's lineage. |
| `is_current_ancestor` | `true` if this snapshot is in the history of the current state. `false` means it was rolled back. |

This is the first place to look after a bad write: find the last snapshot before it, and roll back to it
(see [Time Travel and Branching](./05-time-travel-and-branching.md)).

```sql
SELECT made_current_at, snapshot_id, is_current_ancestor
FROM db.orders.history
ORDER BY made_current_at DESC;
```

## snapshots

One row per snapshot still in the metadata, with what the commit did.

| Column | Meaning |
|---|---|
| `committed_at` | Commit time. |
| `snapshot_id`, `parent_id` | Ids of the snapshot and of its parent. |
| `operation` | `append`, `overwrite`, `delete` or `replace` (a compaction). |
| `manifest_list` | Path of the snapshot's manifest list. |
| `summary` | A map of details: `added-records`, `deleted-records`, `added-data-files`, `total-records`, the Spark app id, and more. |

```sql
-- How many rows did each commit add over the last day?
SELECT committed_at, operation, summary['added-records'] AS added_records
FROM db.orders.snapshots
WHERE committed_at > current_timestamp() - INTERVAL 1 DAY;
```

## metadata_log_entries

One row per metadata file, that is, per change to the table (writes, but also schema or property
changes).

| Column | Meaning |
|---|---|
| `timestamp` | When the metadata file was created. |
| `file` | Its path. |
| `latest_snapshot_id` | The current snapshot at that time. |
| `latest_schema_id` | The current schema version at that time. |
| `latest_sequence_number` | The sequence number of the last commit at that time. |

Useful to find when a schema change happened.

## refs

One row per branch or tag.

| Column | Meaning |
|---|---|
| `name` | Name of the ref, for example `main`. |
| `type` | `BRANCH` (moves with each commit) or `TAG` (fixed). |
| `snapshot_id` | The snapshot it points to. |
| `max_reference_age_in_ms` | How long the ref itself is kept. After that, it can be removed by maintenance. |
| `min_snapshots_to_keep` | For branches: minimum number of snapshots to keep on the branch, whatever their age. |
| `max_snapshot_age_in_ms` | For branches: snapshots older than this can be expired, unless protected by `min_snapshots_to_keep`. |

Use it to check that important tags are retained long enough, and to find the latest snapshot of a branch.

## files

One row per data or delete file in the **current** snapshot. This is the table to use when you want to know
how the data is physically stored.

| Column | Meaning |
|---|---|
| `content` | `0` data file, `1` position delete file, `2` equality delete file. |
| `file_path` | Full path of the file. |
| `file_format` | `PARQUET`, `ORC` or `AVRO`. |
| `spec_id` | Id of the partition spec the file was written with. Differs between files after partition evolution. |
| `partition` | The file's partition values. |
| `record_count` | Number of rows. |
| `file_size_in_bytes` | File size. |
| `column_sizes` | Bytes used by each column, keyed by column id. |
| `value_counts` | Number of values in each column, nulls included. |
| `null_value_counts` | Number of nulls in each column. |
| `nan_value_counts` | Number of NaN values in each floating-point column. |
| `lower_bounds`, `upper_bounds` | Minimum and maximum of each column in this file. Used for file pruning. |
| `key_metadata` | Encryption key information, if the file is encrypted. |
| `split_offsets` | Byte offsets where the file can be split for parallel reads (Parquet row groups). |
| `equality_ids` | For equality delete files: ids of the columns used to match deleted rows. |
| `sort_order_id` | Id of the sort order the file was written with. |
| `readable_metrics` | The statistics above, keyed by column name and decoded into readable values. |

```sql
-- Small-file check: number of files and average size per partition
SELECT partition,
       count(*)                                   AS files,
       round(avg(file_size_in_bytes) / 1048576)   AS avg_mb
FROM db.orders.files
WHERE content = 0
GROUP BY partition
ORDER BY files DESC;
```

There are also `data_files` and `delete_files` tables, which return only one kind of file.

## manifests

One row per manifest in the current snapshot.

| Column | Meaning |
|---|---|
| `path`, `length` | Location and size of the manifest. |
| `content` | `0` for a data manifest, `1` for a delete manifest. |
| `partition_spec_id` | The partition spec of the files it tracks. |
| `added_snapshot_id` | The snapshot that wrote this manifest. |
| `added_data_files_count`, `existing_data_files_count`, `deleted_data_files_count` | How many files it adds, keeps and removes. |
| `partition_summaries` | For each partition field: lower and upper bound, and whether it contains nulls. Used to skip manifests. |

```sql
-- Too many manifests? Time to run rewrite_manifests.
SELECT count(*) AS manifests, round(avg(length) / 1024) AS avg_kb
FROM db.orders.manifests;
```

## partitions

One row per partition, with aggregated counts. The quickest way to see how data is spread.

| Column | Meaning |
|---|---|
| `partition` | Partition values. |
| `spec_id` | Partition spec of the partition. |
| `record_count`, `file_count` | Rows and data files in the partition. |
| `total_data_file_size_in_bytes` | Total size of its data files. |
| `position_delete_record_count`, `position_delete_file_count` | Position deletes waiting to be compacted. |
| `equality_delete_record_count`, `equality_delete_file_count` | Equality deletes waiting to be compacted. |
| `last_updated_at`, `last_updated_snapshot_id` | When the partition last changed. |

Use it to find skewed partitions (one partition much larger than the others) and partitions with many
delete files that need compaction.

## entries

One row per file entry in the manifests of all snapshots: it shows **which files each snapshot added or
removed**.

| Column | Meaning |
|---|---|
| `status` | `0` existing (carried over), `1` added, `2` deleted in this snapshot. |
| `snapshot_id` | The snapshot in which the change happened. |
| `sequence_number` | Order of the change. Higher numbers are more recent. |
| `file_sequence_number` | Sequence number of the commit that originally added the file. |
| `data_file` | Details of the file, same fields as in the `files` table. |
| `readable_metrics` | Decoded statistics of the file. |

```sql
-- Which files did a given snapshot add?
SELECT data_file.file_path, data_file.record_count
FROM db.orders.entries
WHERE snapshot_id = 8333017788700497002 AND status = 1;
```

Useful to track how a file or the table size changed over time.

## all_* tables

`files` and `manifests` only describe the **current** snapshot. Their `all_` versions cover **every snapshot
still in the metadata**:

- **`all_data_files`**, **`all_delete_files`**, **`all_files`**: every file referenced by any snapshot. Use
  them to find the largest files across history, or to measure how much storage old snapshots keep alive
  (and how much `expire_snapshots` would free).
- **`all_manifests`**: every manifest of every snapshot.

```sql
-- Storage used by all snapshots vs the current one
SELECT 'all snapshots' AS scope, round(sum(file_size_in_bytes) / 1073741824, 1) AS gb
FROM (SELECT DISTINCT file_path, file_size_in_bytes FROM db.orders.all_data_files)
UNION ALL
SELECT 'current', round(sum(file_size_in_bytes) / 1073741824, 1)
FROM db.orders.data_files;
```

These tables can return the same file several times (once per snapshot that references it), hence the
`DISTINCT` above.

## Querying a past state

Most metadata tables support time travel too, so you can inspect the files of an older snapshot:

```sql
SELECT count(*) FROM db.orders.files VERSION AS OF 8333017788700497002;
```
