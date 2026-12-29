---
title: Encryption at Rest
---

# Encryption at Rest

Encryption at rest protects stored data: object storage, disks, database files, backups, snapshots, and Kafka
logs. It can be applied at several layers. The higher the layer, the more it protects against, and the more
effort it takes.

## Layers

| Layer | Example | Protects against | Does **not** protect against |
|---|---|---|---|
| **Disk / volume** | EBS encryption, Azure Disk Encryption, LUKS | Stolen disks, discarded hardware | Anyone with access to the running host or the service |
| **Storage service** | S3 SSE-S3 / SSE-KMS, GCS CMEK, ADLS with CMK | Physical theft. With CMK, also access without `kms:Decrypt` | Principals with both storage and key permissions |
| **Database (TDE)** | RDS/Aurora, SQL Server TDE, Snowflake, BigQuery | Stolen files and backups | Users with SQL access |
| **File format** | Parquet Modular Encryption, ORC column encryption | Readers of the files without the column key | Users given the key |
| **Application / column** | Encrypt a field before writing (AWS Encryption SDK, Tink, Vault Transit) | DBAs, storage admins, most breaches | Whoever holds the key in the application |

Turn on encryption at the storage and database layers everywhere: it is cheap and transparent. Add file-level or
application-level encryption for **restricted** columns.

## Cloud object storage

### AWS S3

- Every new object is encrypted (SSE-S3 by default). For sensitive buckets, use **SSE-KMS with a
  customer-managed key** and enable **S3 Bucket Keys** to reduce KMS costs.
- Enforce it with policies:

```json
{
  "Sid": "DenyUnencryptedOrWrongKey",
  "Effect": "Deny",
  "Principal": "*",
  "Action": "s3:PutObject",
  "Resource": "arn:aws:s3:::lake-prod-restricted/*",
  "Condition": {
    "StringNotEquals": {
      "s3:x-amz-server-side-encryption-aws-kms-key-id": "arn:aws:kms:eu-west-1:123456789012:key/abcd-..."
    }
  }
}
```

- Also deny non-TLS access (`"aws:SecureTransport": "false"`) and enable **Block Public Access** at the account
  level.

### Azure and GCP

- **ADLS Gen2 / Blob**: encrypted by default with Microsoft-managed keys. Configure **customer-managed keys in Key
  Vault** for sensitive accounts, and consider infrastructure (double) encryption.
- **GCS / BigQuery**: Google-managed by default. Use **CMEK** with Cloud KMS, and enforce it with the organization
  policy `constraints/gcp.restrictNonCmekServices`.

## Hadoop: HDFS transparent encryption

HDFS **encryption zones** encrypt files end to end with keys from the **Hadoop KMS** (or Ranger KMS):

```bash
hadoop key create finance-key
hdfs crypto -createZone -keyName finance-key -path /data/finance
```

Each file gets its own data key (DEK), wrapped by the zone key (EZ key). Data is encrypted and decrypted by the
client, so DataNodes only ever see ciphertext.

## Parquet Modular Encryption

Parquet (1.12+) can encrypt individual columns, and the footer, with different keys. Spark supports this through
a KMS client:

```python
spark.conf.set("parquet.crypto.factory.class",
               "org.apache.parquet.crypto.keytools.PropertiesDrivenCryptoFactory")
spark.conf.set("parquet.encryption.kms.client.class", "com.example.MyKmsClient")

(df.write
   .option("parquet.encryption.column.keys", "pii_key:email,phone;finance_key:salary")
   .option("parquet.encryption.footer.key", "footer_key")
   .parquet("s3://lake/silver/customers"))
```

Readers without access to `pii_key` can still read the other columns. This is useful when files are shared
outside the platform's access-control layer.

## Application-level (field) encryption

Encrypt values before they reach storage, for example in the ingestion job:

- Use a vetted library: **AWS Encryption SDK**, **Google Tink**, or **Vault Transit** (encryption as a service).
  Never write your own crypto.
- Decide how lookups and joins will work. Randomised encryption (AES-GCM) cannot be used in `WHERE` or `JOIN`.
  Use a deterministic token or HMAC column for joins, alongside the encrypted value for authorised decryption.
- Plan key rotation. Vault Transit supports `rewrap` without exposing plaintext.

## Don't forget

- **Backups and snapshots**: same encryption and key policy as the source. Copies to another region or account
  need key access there.
- **Temporary and spill data**: Spark shuffle and spill files (`spark.io.encryption.enabled=true`), local disks of
  ephemeral clusters, Airflow/dbt temp files.
- **Kafka**: brokers do not encrypt log segments. Use encrypted volumes, or encrypt the payload on the client for
  sensitive topics.
- **Exports and extracts**: CSVs sent by SFTP or email, notebook downloads, BI caches.
- **Logs**: they often contain more PII than the tables do.
