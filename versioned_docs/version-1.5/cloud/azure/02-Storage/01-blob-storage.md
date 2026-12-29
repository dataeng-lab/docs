# Blob Storage

Blob Storage is Azure's object store: files of any kind (logs, images, backups, Parquet, video) stored in containers and reached over HTTPS. It's cheap, scales without planning, and is the base layer for most data lakes on Azure.

## Structure

- **Account → container → blob.** A container is like a top-level folder; there's no limit on the number of blobs in it.
- Without a hierarchical namespace, "folders" are just prefixes in the blob name (`sales/2026/12/file.parquet`). With it enabled, they're real directories. See [Data Lake Storage Gen2](./02-data-lake-gen2.md).
- Blob URL: `https://<account>.blob.core.windows.net/<container>/<blob-name>`

## Blob types

| Type | Built for | Typical use |
|---|---|---|
| **Block blob** | Uploading a file as a set of blocks, then committing them | Almost everything: documents, media, data files |
| **Append blob** | Adding blocks to the end only | Logs written continuously |
| **Page blob** | Random reads and writes in 512-byte pages | Disks (managed disks use them under the hood) |

## Access tiers

| Tier | Minimum retention | Access | Use for |
|---|---|---|---|
| **Hot** | None | Online, lowest access cost | Data read or written often |
| **Cool** | 30 days | Online | Data read occasionally: older backups, recent archives |
| **Cold** | 90 days | Online | Data read rarely but needed quickly |
| **Archive** | 180 days | **Offline**: must be rehydrated first | Long-term retention, compliance copies |

- Storage gets cheaper and access gets more expensive as you go down the table. Deleting or moving a blob before the minimum retention period incurs an early deletion charge.
- Cool and cold have a slightly lower availability SLA than hot, but the same durability.
- **Archive rehydration:** copy or re-tier the blob to an online tier. Standard priority can take up to 15 hours; high priority is usually under an hour for objects under 10 GB, and costs more.
- The account has a default tier (hot or cool). You can override it per blob.
- Premium block blob accounts don't use tiers: everything is on SSD.

## Lifecycle management

Rules move or delete blobs based on age (since creation, last modification or last access) and filters (prefix, blob index tags). They run once a day.

```json
{
  "rules": [{
    "name": "age-out-raw",
    "enabled": true,
    "type": "Lifecycle",
    "definition": {
      "filters": { "blobTypes": ["blockBlob"], "prefixMatch": ["raw/"] },
      "actions": {
        "baseBlob": {
          "tierToCool":    { "daysAfterModificationGreaterThan": 30 },
          "tierToArchive": { "daysAfterModificationGreaterThan": 180 },
          "delete":        { "daysAfterModificationGreaterThan": 2555 }
        }
      }
    }
  }]
}
```

## Data protection

- **Soft delete** for blobs and for containers: deleted data is kept for a retention period (1 to 365 days) and can be restored.
- **Versioning:** every overwrite keeps the previous version automatically. Pair it with lifecycle rules to delete old versions, or costs grow quietly.
- **Snapshots:** read-only, point-in-time copies of a blob that you create manually.
- **Point-in-time restore:** restore block blobs in a container to an earlier state. Needs versioning, soft delete and change feed.
- **Immutable storage (WORM):** time-based retention policies or legal holds at container or version level. Locked policies can't be shortened, even by an admin. Used for financial and legal compliance.
- **Resource lock** on the account protects against deleting the account itself, not the blobs inside it.

## Other features

- **Object replication:** asynchronously copies block blobs between two accounts (for example to another region or for a read copy close to users), with rules per container.
- **Change feed:** an ordered log of blob changes (create, update, delete) that you can process later.
- **Blob index tags:** key-value tags on blobs that you can query across a whole account and use in lifecycle filters.
- **Event Grid events:** blob created or deleted events can trigger Functions, Logic Apps or pipelines. See [Messaging](../07-Integration/00-messaging.md).
- **Static website hosting:** serves a `$web` container as a website. Put Front Door or a CDN in front for a custom domain with HTTPS.
- **Query and analytics:** engines such as Synapse serverless SQL, Databricks and Fabric read blobs directly.

## Uploading data

AzCopy is the fastest way to move data from the command line. It parallelizes and resumes transfers.

```bash
azcopy login                           # sign in with Entra ID
azcopy copy './exports/*' \
  'https://myaccount.blob.core.windows.net/raw/exports/' --recursive
azcopy sync './exports' \
  'https://myaccount.blob.core.windows.net/raw/exports' --delete-destination=true
```

Large files are uploaded as blocks in parallel by the SDKs and AzCopy, so you rarely deal with the block API yourself. A single block blob can hold roughly 190 TiB.

## Gotchas

- Listing "folders" in a flat namespace means listing prefixes, which is slow on huge containers. Renaming a folder means copying every blob.
- Archive is offline. A pipeline that hits an archived blob fails until it's rehydrated.
- Versioning and soft delete without lifecycle rules keep every old copy forever, and you pay for all of them.
- Many tiny files cost more in transactions than the storage itself. Batch small records into larger files.
