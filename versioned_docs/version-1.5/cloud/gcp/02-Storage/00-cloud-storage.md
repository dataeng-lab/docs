# Cloud Storage

Cloud Storage is Google Cloud's object store: files (objects) in buckets, reachable over HTTPS from anywhere. It's the default landing zone for a data lake, backups, exports, static assets and anything BigQuery, Dataproc or Dataflow read in bulk. The AWS equivalent is S3.

## Buckets and objects

- A **bucket** holds objects. Bucket names are **globally unique** and can't be renamed; you recreate and copy instead.
- An **object** is a file plus metadata (content type, cache control, custom key/value pairs). Max object size is **5 TiB**.
- The namespace is **flat**. `logs/2026/12/08/app.json` is one object name; the "folders" in the console are just prefixes.
- **Hierarchical namespace** buckets add real folders with atomic folder renames, which helps Spark and Hadoop jobs that rename output directories. It must be enabled at bucket creation.
- Consistency is **strong and global**: once a write or delete returns, every read and listing sees it.

## Locations

| Location type | Where the data lives | Use it for |
|---|---|---|
| Region | One region | Data processed by compute in that region (cheapest, lowest latency) |
| Dual-region | Two specific regions | High availability with control over which regions. **Turbo replication** gives a 15-minute RPO |
| Multi-region | A large area (US, EU, ASIA) | Content served to users across a continent |

The location is set at creation and can't be changed. Keep data in the same region as the jobs that read it to avoid egress charges.

## Storage classes

| Class | Minimum storage duration | Retrieval fee | Typical access |
|---|---|---|---|
| Standard | None | None | Hot data, accessed often |
| Nearline | 30 days | Yes | About once a month or less |
| Coldline | 90 days | Yes | About once a quarter or less |
| Archive | 365 days | Yes | Less than once a year: compliance, disaster recovery |

- All classes return data in **milliseconds**. Unlike AWS Glacier, there's no restore step.
- The access frequencies are guidance for cost, not limits. Colder classes cost less to store and more to read. Deleting or moving an object before the minimum duration is billed as if it stayed.
- A bucket has a default class; each object can have its own.
- **Autoclass** moves each object between classes based on its own access pattern, with no retrieval fees. Use it when access is unpredictable.

## Lifecycle rules

Lifecycle rules change the class of objects or delete them based on age, creation date, number of newer versions, or prefix/suffix.

```json
{
  "rule": [
    { "action": { "type": "SetStorageClass", "storageClass": "NEARLINE" },
      "condition": { "age": 30, "matchesPrefix": ["raw/"] } },
    { "action": { "type": "Delete" },
      "condition": { "age": 365 } }
  ]
}
```

Apply with `gcloud storage buckets update gs://my-bucket --lifecycle-file=lifecycle.json`.

## Protecting data

- **Soft delete:** deleted objects are kept for a retention window (7 days by default, configurable or off) and can be restored.
- **Object versioning:** overwriting or deleting keeps the previous version as noncurrent. Pair it with a lifecycle rule that deletes old noncurrent versions, or storage grows forever.
- **Retention policy:** objects can't be deleted or overwritten until they reach a minimum age. **Bucket Lock** makes the policy permanent, for compliance (WORM).
- **Object holds:** freeze individual objects. A **temporary hold** blocks changes until you release it. An **event-based hold** blocks changes until released, and then the retention period starts counting from that moment (for example, keep 7 years after a contract ends).

## Access control

- **Uniform bucket-level access** (recommended, default for new buckets): only IAM decides access, granted on the project or the bucket. Simple to audit.
- **Fine-grained access** adds per-object ACLs on top of IAM. It's legacy and hard to reason about; avoid it unless you need per-object grants.
- Common IAM roles: `roles/storage.objectViewer`, `roles/storage.objectCreator`, `roles/storage.objectUser`, `roles/storage.admin`. See [IAM](../01-Security/00-iam.md).
- **Public access prevention** blocks any public grant on a bucket or a whole organization.
- **Signed URLs** give time-limited access to one object (read or upload) to someone without a Google identity.
- From a VPC, reach Cloud Storage privately through Private Google Access or Private Service Connect. **VPC Service Controls** stop data leaving a defined perimeter.

## Encryption

Data is always encrypted at rest and in transit; it can't be turned off. Envelope encryption: each object is encrypted with a **data encryption key (DEK)**, and the DEK is encrypted with a **key encryption key (KEK)**. The options differ in who controls the KEK.

| Option | Who holds the KEK |
|---|---|
| Google default encryption | Google manages everything |
| **CMEK** (customer-managed keys) | You, in Cloud KMS. You control rotation, disabling and IAM on the key. See [KMS](../01-Security/01-kms-secrets.md) |
| **CSEK** (customer-supplied keys) | You send the key with each request; Google doesn't store it. Lose it and the data is gone |

## Performance

- A bucket starts with a request-rate budget and scales up as traffic grows. Ramp up gradually rather than jumping to tens of thousands of requests per second.
- Avoid object names that are sequential (timestamps or counters at the start), which concentrate load. Spread them with a hash prefix if you write at a very high rate.
- Large uploads: use resumable uploads, and parallel composite uploads (`gcloud storage cp` does this automatically for big files).
- Prefer fewer large files over millions of tiny ones for analytics.

## Commands

`gcloud storage` replaces the older `gsutil`.

```bash
gcloud storage buckets create gs://my-bucket --location=europe-west1 --uniform-bucket-level-access
gcloud storage cp ./data/*.csv gs://my-bucket/raw/
gcloud storage ls -l gs://my-bucket/raw/
gcloud storage rsync ./local-dir gs://my-bucket/backup --recursive
gcloud storage rm gs://my-bucket/raw/old.csv
```

## Pricing

- **Storage** per GB per month, by class and location.
- **Operations**: Class A (writes, lists) cost more than Class B (reads).
- **Retrieval** per GB for Nearline, Coldline and Archive.
- **Network egress**: free inside the same region to most Google Cloud services, charged across regions and to the internet.
- Early deletion charges for colder classes.
