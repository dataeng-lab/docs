# Cloud KMS and Secret Manager

Google Cloud encrypts all data at rest by default. Cloud KMS lets you control the keys yourself when compliance requires it, and Secret Manager stores application secrets such as passwords and API keys. Use KMS for keys that protect data, and Secret Manager for credentials your code reads.

## Encryption at rest: who holds the key

| Option | Who manages the key | Where |
|---|---|---|
| Google default encryption | Google, automatically | Every service, no setup |
| **CMEK** (customer-managed encryption keys) | You, in Cloud KMS | Most data services: Cloud Storage, BigQuery, Compute Engine disks, Cloud SQL, Pub/Sub, Dataflow, Spanner... |
| **CSEK** (customer-supplied encryption keys) | You, outside Google; sent with each request | Only Cloud Storage and Compute Engine |

- With CMEK you can disable or destroy the key to make the data unreadable, and every use of the key is logged.
- With CSEK, if you lose the key, Google can't recover the data.
- In transit, traffic is encrypted between Google data centers and with TLS to Google APIs.

## Envelope encryption

Services don't encrypt your data directly with your KMS key. They generate a **data encryption key (DEK)**, encrypt the data with it, then encrypt (wrap) the DEK with a **key encryption key (KEK)** that lives in KMS. Only the wrapped DEK is stored next to the data. To read, the service asks KMS to unwrap the DEK. This keeps large data out of KMS and makes rotation cheap.

## Cloud KMS

- **Hierarchy:** key ring (a regional grouping) → key → key versions. Key rings and keys can't be deleted; key versions can be destroyed after a waiting period.
- **Location:** pick the same location as the data the key protects (a regional bucket needs a key in that region or a compatible multi-region).
- **Protection levels:**
  - Software
  - HSM (Cloud HSM, FIPS 140-2 Level 3 hardware)
  - External (Cloud EKM): the key stays in a third-party key manager outside Google.
- **Key purposes:** symmetric encryption, asymmetric encryption, asymmetric signing, MAC.
- **Rotation:** automatic rotation on a schedule for symmetric keys. Old versions stay available to decrypt existing data.
- **Access:** IAM roles such as `roles/cloudkms.cryptoKeyEncrypterDecrypter`, granted to the service agent of the service using the key.
- **Autokey:** creates keys on demand with recommended settings when a resource needs CMEK, so teams don't manage key rings by hand.

## Secret Manager

- Stores secrets as **versions** (each update creates a new version; reference `latest` or a pinned number).
- **Replication:** automatic (Google chooses locations) or user-managed (you list the regions).
- **IAM per secret:** grant `roles/secretmanager.secretAccessor` to the service account that needs it, on that secret only.
- **Rotation:** Secret Manager sends a Pub/Sub notification on a schedule; your code (for example a Cloud Run function) creates the new version.
- **Using secrets:** Cloud Run and Cloud Run functions can mount secrets as environment variables or files; GKE uses the Secret Manager add-on or CSI driver.
- Can be encrypted with CMEK. Every access is recorded in audit logs.

:::tip
Don't put secrets in environment variables in Terraform, container images or source code. Store them in Secret Manager and give the workload's service account access.
:::

## Certificate Manager

Manages TLS certificates (Google-managed or uploaded) for load balancers, including wildcard certificates and certificate maps for many domains.
