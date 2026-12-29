---
title: Schema Evolution
---

# Schema Evolution

Tables change: a new column is needed, a name turns out to be confusing, a type is too small. In many
systems, these changes mean rewriting the data or breaking readers. In Iceberg, most schema changes are
**metadata-only**: they create a new schema version in a new metadata file, and no data file is touched.

## Why it is safe: column ids

Iceberg identifies every column by a unique **id**, stored in the metadata and in the data files. Names are
just labels attached to ids.

This avoids the classic problems of formats that match columns by name or by position:

- **Rename**: the id stays the same, so old files are read correctly under the new name.
- **Drop then re-add** a column with the same name: it gets a new id, so old values never "come back" by
  accident.
- **Reorder**: position doesn't matter, only ids do.

:::tip
Treat schema changes like a product release, not a technical detail. Downstream jobs, views, dashboards and
APIs depend on your schema. Announce changes before making them.
:::

## The supported changes

| Change | Rewrites data? | Risk for consumers |
|---|---|---|
| Add a column | No | Low: old readers ignore it |
| Drop a column | No | High: queries using it fail |
| Rename a column | No | Medium: queries using the old name fail |
| Reorder columns | No | Low, except for `SELECT *` consumers that rely on position |
| Widen a type | No | Low |
| Change to an incompatible type | Not supported in place | — |

## Add a column

```sql
ALTER TABLE db.orders
  ADD COLUMN discount_rate DOUBLE
  COMMENT 'Discount applied to the order, between 0 and 1';
```

Existing rows read the new column as `null`. Old readers that don't know the column simply don't see it.

You can also add a column at a specific position, or inside a struct:

```sql
ALTER TABLE db.orders ADD COLUMN channel STRING AFTER customer_id;
ALTER TABLE db.orders ADD COLUMN shipping.carrier STRING;
```

Good practices:

- **Use explicit names**, including the unit when there is one: `amount_eur`, `duration_seconds`.
- **Keep changes additive.** Adding is safe. Repurposing an existing column for a new meaning is not.
- **Document the column** with a `COMMENT`, and in your data catalog.

## Rename a column

```sql
ALTER TABLE db.orders RENAME COLUMN amount TO amount_eur;
```

The data is fine, but every query, view or report that uses `amount` now fails. Coordinate with consumers,
or expose the old name through a view during a transition period.

## Drop a column

```sql
ALTER TABLE db.orders DROP COLUMN legacy_status;
```

The column disappears from the current schema. The values are still in the data files and still readable
through older snapshots with time travel, until those snapshots are expired. After that, they are gone.

The safest process:

1. Announce the column as deprecated.
2. Check that no job or query uses it anymore (query logs help).
3. Drop it.

## Reorder columns

```sql
ALTER TABLE db.orders ALTER COLUMN channel FIRST;
ALTER TABLE db.orders ALTER COLUMN channel AFTER customer_id;
```

This only changes the order in the schema. Files are not rewritten.

## Change a column type

Iceberg allows **type promotions**, that is, changes to a wider type that can hold every existing value
without loss:

| From | To |
|---|---|
| `int` | `long` (`BIGINT`) |
| `float` | `double` |
| `decimal(P, S)` | `decimal(P2, S)` with `P2` greater than `P` (same scale) |

```sql
ALTER TABLE db.orders ALTER COLUMN quantity TYPE BIGINT;
```

Any other change, such as `string` to `int`, or `long` back to `int`, is **rejected**, because existing
values might not fit. For those, migrate in steps:

1. Add a new column with the target type.
2. Backfill it with a conversion (`UPDATE ... SET new_col = CAST(old_col AS INT)`), handling values that
   don't convert.
3. Move consumers to the new column.
4. Drop the old column.

Test this on a copy of the table first: a failed cast discovered in production is expensive.

## Default values

Format version 3 adds column **default values**: a value returned for rows written before the column
existed, and used when a writer doesn't provide one. On version 2 tables, a new column is always `null` for
existing rows.

## Partition changes

Changing how a table is partitioned is also a metadata-only operation, called **partition evolution**. See
[Partitioning](./04-partitioning.md).

## Undoing a bad change

Because schema changes don't touch data files, most of them are easy to undo with the opposite change:
rename the column back, or move it back to its old position.

A drop is harder to undo. Re-adding a column with the same name creates a **new** column with a new id, so
the old values don't come back. To recover them, read an older snapshot with time travel (see
[Time Travel and Branching](./05-time-travel-and-branching.md)) and backfill the new column from it.

:::note
Rolling back to an older snapshot restores the **data** of that snapshot, but not the old schema: the
schema is a property of the table, not of a snapshot.
:::
