---
title: Reading and Writing
---

# Reading and Writing in Apache Iceberg

This page follows a query through the three layers described in [Architecture](./01-architecture.md):
first a write, then a read. Understanding these two paths explains most of Iceberg's behavior: why commits
are atomic, why reads are fast, and why small files become a problem.

## The write path

Take this statement, run from Spark:

```sql
INSERT INTO db.orders VALUES (1001, DATE '2024-03-01', 250.0);
```

![Iceberg write path](./img/write.drawio.png)

1. **Load the current table state.** The engine asks the catalog for the current metadata file and reads
   it. It now knows the schema, the partition spec and the sort order, so it can organize the new data
   correctly.
2. **Write the data files.** New rows are written as Parquet (or ORC/Avro) files, split by partition and
   sorted if the table has a sort order. Nothing is visible to readers yet.
3. **Write manifest files.** A new manifest lists the new data files, with their partition values and
   column statistics (min, max, null counts).
4. **Write a manifest list.** It references the new manifest, plus the existing manifests that are still
   part of the table. Unchanged manifests are reused, not copied.
5. **Write a new metadata file.** It contains a new snapshot pointing to the new manifest list, and marks
   it as current.
6. **Commit: swap the pointer.** The engine asks the catalog to move the pointer from the old metadata file
   to the new one, **only if the pointer hasn't changed since step 1**. If it succeeds, the write becomes
   visible to everyone at once.

### What happens with concurrent writers

Iceberg uses **optimistic concurrency**: writers don't lock the table, they just check at commit time that
nobody committed in between.

If another writer committed first, the swap in step 6 fails. The engine then reloads the new table state
and checks whether the two writes really conflict:

- Two `INSERT`s into the table don't conflict. The engine simply rebuilds its metadata on top of the new
  state and retries. The data files written in step 2 are reused.
- An `UPDATE` and a `DELETE` touching the same files do conflict. One of them fails and must be rerun.

This is why Iceberg can support several writers (a streaming job and a nightly batch, for example) on the
same table safely.

:::note
A newly created, empty table has a metadata file but no manifest list and no manifests, because no data
file has been written yet.
:::

## The read path

Now a query:

```sql
SELECT customer_id, amount
FROM db.orders
WHERE order_date = DATE '2024-03-01' AND amount > 1000;
```

![Iceberg read path](./img/read.drawio.png)

1. **Ask the catalog** for the current metadata file of `db.orders`.
2. **Read the metadata file.** The engine gets the schema, the partition specs and the
   `current-snapshot-id`, then finds that snapshot's manifest list.
3. **Prune manifests with the manifest list.** Each entry in the manifest list stores the range of partition
   values its manifest covers. Manifests that can't contain `order_date = 2024-03-01` are skipped without
   being opened.
4. **Prune data files with the manifests.** In the remaining manifests, the engine checks each file's
   partition values and column bounds. A file whose `amount` upper bound is 800 can't match
   `amount > 1000`, so it is skipped.
5. **Read only the matching files.** The engine reads the remaining data files (and applies any delete
   files), reading only the `customer_id` and `amount` columns thanks to Parquet's columnar layout.

The important point: **the engine never lists directories**. It goes straight from the catalog to a precise
list of files using metadata alone. On object storage, where listing thousands of prefixes is slow, this
makes query planning much faster than with Hive tables.

## Consistency for readers

A reader works on **one snapshot** from start to end. If a writer commits while the query runs, the query
keeps reading the snapshot it started with. Readers never see a half-written result, and they never block
writers.

## Why small files hurt

Every commit writes at least one new data file, one manifest, one manifest list and one metadata file. A
streaming job that commits every minute creates thousands of small files a day. Reads then slow down,
because every file has to be opened, and planning slows down, because there is more metadata to scan.

The fix is regular maintenance: compaction, manifest rewrites and snapshot expiration. See
[Maintenance and Optimization](./06-maintenance-and-optimization.md).
