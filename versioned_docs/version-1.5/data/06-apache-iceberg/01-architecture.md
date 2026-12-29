---
title: Architecture
---

# Apache Iceberg Architecture

**Apache Iceberg** is an open **table format** for large analytic datasets. It is not a storage engine or a
query engine: your data still lives as Parquet, ORC or Avro files in object storage (S3, GCS, ADLS) or HDFS,
and engines like Spark, Trino, Flink or Snowflake still run the queries. What Iceberg adds is a layer of
**metadata** that tells every engine exactly which files make up the table at any moment.

That metadata is what gives a pile of files the features of a database table:

- **ACID transactions**: a write is either fully visible or not visible at all, even with several writers.
- **Schema evolution**: add, drop, rename or reorder columns without rewriting data. See
  [Schema Evolution](./03-schema-evolution.md).
- **Hidden partitioning and partition evolution**: see [Partitioning](./04-partitioning.md).
- **Time travel**: query the table as it was yesterday. See
  [Time Travel and Branching](./05-time-travel-and-branching.md).
- **Fast planning**: engines find the files they need from metadata, without listing directories.

## Why a table format was needed

Before Iceberg, the common approach was the **Hive table format**: a table is a directory, and a partition
is a sub-directory (`orders/date=2024-01-01/`). This works, but it has real problems at scale:

- To find the files, the engine has to **list directories**, which is slow on object storage.
- There are **no atomic commits**. A reader can see half of a write, and two writers can overwrite each
  other.
- Changing the partitioning means **rewriting the whole table**.
- Statistics are kept per partition, not per file, so engines can't skip files precisely.

Iceberg solves this by tracking the table at the **file level**, in its own metadata files, instead of
relying on the directory layout.

## The three layers

![Iceberg layers](/img/bigdata/iceberg/00-layers.png)

1. **Catalog layer**: knows where the current metadata of each table is.
2. **Metadata layer**: a tree of files describing the schema, partitioning, snapshots and data files.
3. **Data layer**: the actual data files and delete files.

### Catalog layer

The catalog maps a table name (`db.orders`) to the location of its **current metadata file**. This
reference is called the **metadata pointer**.

The catalog has one critical job: **swap the pointer atomically**. A commit is complete exactly when the
pointer moves to the new metadata file. That single atomic swap is what makes Iceberg transactions work.

Where the pointer is stored depends on the catalog:

| Catalog | Where the pointer lives |
|---|---|
| **REST catalog** | Behind an HTTP API (Apache Polaris, Unity Catalog, Nessie, AWS Glue and others implement it). The recommended choice for new projects, because any engine can talk to it. |
| **AWS Glue** | A table property called `metadata_location`. |
| **Hive Metastore** | The `metadata_location` table property of the Hive table. |
| **JDBC** | A row in a relational database table. |
| **Hadoop (filesystem) catalog** | A file named `version-hint.text` in the table's `metadata/` folder. Simple, but it relies on atomic renames, which most object stores don't guarantee. Use it only for tests. |

:::note
S3 is a storage, not a catalog. An Iceberg table on S3 still needs a catalog (Glue, REST, Hive, JDBC...) to
hold its pointer.
:::

## Metadata layer

The metadata layer is a tree with three kinds of files. Reading from the top down:

```text
metadata file (v3.metadata.json)
  └── snapshot  ──► manifest list (snap-...avro)
                      ├── manifest file (...-m0.avro) ──► data files / delete files
                      └── manifest file (...-m1.avro) ──► data files / delete files
```

### Metadata file

A JSON file that describes the table as a whole:

- the **schemas** (current and past) and the current schema id,
- the **partition specs** (current and past),
- the **sort orders**,
- table **properties** (compression codec, write modes...),
- the list of **snapshots**, and which one is current,
- **refs**: named branches and tags pointing to snapshots.

Every change to the table (a write, a schema change, a property change) produces a **new** metadata file.
Old ones are kept, which is what allows time travel. A trimmed example:

```json title="metadata/v2.metadata.json"
{
  "format-version": 2,
  "location": "s3://warehouse/ecommerce/employees",
  "current-schema-id": 0,
  "schemas": [{
    "schema-id": 0,
    "fields": [
      { "id": 1, "name": "id",        "type": "int" },
      { "id": 2, "name": "role",      "type": "string" },
      { "id": 3, "name": "join_date", "type": "date" }
    ]
  }],
  "default-spec-id": 0,
  "partition-specs": [{
    "spec-id": 0,
    "fields": [{ "name": "join_date_month", "transform": "month", "source-id": 3 }]
  }],
  "properties": { "write.parquet.compression-codec": "zstd" },
  "current-snapshot-id": 1223704394949634677,
  "refs": { "main": { "snapshot-id": 1223704394949634677, "type": "branch" } },
  "snapshots": [{
    "snapshot-id": 1223704394949634677,
    "timestamp-ms": 1762106187670,
    "summary": { "operation": "append", "added-data-files": "5", "added-records": "5" },
    "manifest-list": "s3://warehouse/ecommerce/employees/metadata/snap-1223704394949634677-1-ada3.avro"
  }]
}
```

Notice that columns are identified by an **id**, not by their name. This is what makes renaming a column
safe: the data files store the id, so the name can change freely.

### Manifest list

Each **snapshot** (the state of the table after one commit) has one **manifest list**, an Avro file that
lists the manifest files of that snapshot. For each manifest, it stores a summary:

- how many files were added, kept or deleted,
- the **range of partition values** the manifest covers.

The engine uses those partition ranges to **skip whole manifests** that can't contain matching rows, before
even opening them.

### Manifest file

A **manifest file** (Avro) lists a group of data files or delete files, with detailed **statistics for each
file**:

| Field | Meaning |
|---|---|
| `file_path`, `file_format` | Where the file is and its format (Parquet, ORC, Avro). |
| `partition` | The partition values of the rows in this file. |
| `record_count`, `file_size_in_bytes` | Size of the file. |
| `value_counts`, `null_value_counts` | Per column: how many values and how many nulls. |
| `lower_bounds`, `upper_bounds` | Per column: minimum and maximum value in this file. |

The min/max bounds are what makes **file pruning** possible: for `WHERE amount > 1000`, the engine skips
every file whose `upper_bound` for `amount` is below 1000. These statistics are collected **when the file is
written**, so they never require a separate, expensive "compute stats" job, unlike Hive.

A manifest tracks either data files or delete files, never both, but both kinds use the same structure.

## Data layer

The data layer holds two kinds of files, usually on object storage or HDFS:

- **Data files**: the table rows, in Parquet (the most common), ORC or Avro. See
  [Parquet](../03-file-formats/01-parquet.md).
- **Delete files**: lists of rows that have been deleted, so that a delete or update doesn't always have to
  rewrite a whole data file.

Files are **never modified** once written. Every change writes new files and a new snapshot that points to
them. This is the key idea of the whole design: because files are immutable, a snapshot is a stable,
consistent view of the table forever (until it is expired).

### Handling updates and deletes: COW vs MOR

Since files can't be modified, Iceberg offers two strategies for row-level changes (`UPDATE`, `DELETE`,
`MERGE`):

| | Copy-on-Write (COW) | Merge-on-Read (MOR) |
|---|---|---|
| **On write** | Rewrites every data file that contains a changed row | Writes small delete files (and new data files for updated rows) |
| **On read** | Nothing extra: files are already clean | Engine must merge delete files with data files |
| **Write cost** | High: changing 1 row rewrites a whole file | Low |
| **Read cost** | Low | Higher, and grows until compaction runs |
| **Good for** | Tables read often, updated rarely in big batches | Frequent small updates, streaming upserts, CDC |

There are two kinds of delete files in MOR:

- **Position deletes**: "row 42 of file `A.parquet` is deleted". Precise and cheap to apply on read. Spark
  produces these.
- **Equality deletes**: "every row where `id = 7` is deleted". Cheap to write (the writer doesn't need to
  find the row), but more expensive to apply on read. Used mostly by streaming writers like Flink.

:::note
Format version 3 replaces position delete files with **deletion vectors**: compact bitmaps, at most one per
data file, which are faster to read.
:::

The strategy is chosen per operation with table properties:

```sql
ALTER TABLE db.orders SET TBLPROPERTIES (
  'write.delete.mode' = 'merge-on-read',
  'write.update.mode' = 'merge-on-read',
  'write.merge.mode'  = 'copy-on-write'
);
```

The default is `copy-on-write`. With MOR, run compaction regularly so delete files don't pile up. See
[Maintenance and Optimization](./06-maintenance-and-optimization.md).
