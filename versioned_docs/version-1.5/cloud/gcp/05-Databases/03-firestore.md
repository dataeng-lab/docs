# Firestore

Firestore is a serverless document database: no instances to size, automatic scaling, and you pay per read, write and GB stored. It suits mobile and web backends, user profiles, catalogs and app state, especially when clients need real-time updates or offline support.

:::note
Cloud Datastore is now **Firestore in Datastore mode**. Existing Datastore applications keep working on the same API, and new projects choose a mode when they create a database.
:::

## Native mode or Datastore mode

| | Native mode | Datastore mode |
|---|---|---|
| API | Firestore API and Firebase SDKs | Datastore API |
| Data model | Collections and documents | Kinds and entities |
| Real-time listeners and offline sync | Yes | No |
| Typical use | New mobile, web and server apps | Server apps, existing Datastore code |

A project can have several databases, each in either mode.

## Data model (Native mode)

- A **document** is a set of fields (strings, numbers, maps, arrays, timestamps, geopoints, references). Max size **1 MiB**.
- Documents live in **collections**; a document can hold **subcollections**. Paths alternate: `users/alice/orders/1234`.
- There's no fixed schema. Documents in one collection can have different fields.

### Datastore mode terms

| Datastore | Relational equivalent |
|---|---|
| Kind | Table |
| Entity | Row |
| Property | Column |
| Key | Primary key |

Datastore mode supports GQL, a SQL-like query language for entities.

## Consistency and transactions

- Reads and queries are **strongly consistent** in both modes. (Old Datastore needed ancestor queries for strong consistency; that's no longer the case.)
- **Transactions** are ACID and can span documents across collections. Batched writes apply several writes atomically without reads.

## Indexes and queries

- Every field gets a **single-field index** automatically.
- Queries that filter or sort on several fields need a **composite index**. The error message gives a link to create it.
- Queries return documents from one collection (or one collection group). No joins: denormalize or read related documents separately.
- Cost scales with documents returned, not with collection size.

## Clients and security

- Mobile and web apps talk to Firestore directly through the Firebase SDKs, with **real-time listeners** and **offline persistence**.
- Direct client access is protected by **Security Rules** (per-document conditions on the signed-in user).
- Server code uses the Google Cloud client libraries and is authorized with **IAM**. See [IAM](../01-Security/00-iam.md).

## Operations

- **TTL policies** delete documents after a timestamp field passes.
- **Point-in-time recovery** (up to 7 days), scheduled backups, and managed export to Cloud Storage (which BigQuery can load).
- Locations: regional or multi-region (higher availability).
- **Firestore with MongoDB compatibility** accepts MongoDB drivers and queries on top of Firestore storage.

## Gotchas

- A single document handles a limited sustained write rate (around one write per second). Counters and hot documents need sharding.
- Sequential document IDs or indexed timestamps that only increase create hotspots at high write rates. Let Firestore generate IDs.
- Every read is billed. Listeners on large collections and wide fan-out reads get expensive.

## When not to use it

- Analytics or aggregations over many documents: export to BigQuery.
- Complex relational queries and joins: Cloud SQL or AlloyDB.
- Very high write throughput time series: Bigtable.
