---
title: Key Management
---

# Key Management

Encryption only moves the problem: the data is safe as long as the **keys** are. Key management covers how keys
are generated, stored, used, rotated, and destroyed.

## KMS and HSM

- **HSM (Hardware Security Module)**: tamper-resistant hardware that generates and stores keys and performs
  cryptographic operations. Keys never leave it in clear text. Certified to FIPS 140-2/140-3.
- **KMS (Key Management Service)**: a managed service, usually backed by HSMs, that exposes key operations
  through an API with IAM and audit logging. Examples: **AWS KMS**, **Azure Key Vault**, **Google Cloud KMS**,
  **HashiCorp Vault Transit**, Hadoop KMS (for HDFS encryption zones).

Applications never see the master key. They call `Encrypt`, `Decrypt`, or `GenerateDataKey` (see
[envelope encryption](./01-encryption-fundamentals.md#envelope-encryption)).

## Who controls the key?

| Model | Key managed by | Control | Notes |
|---|---|---|---|
| **Platform-managed** (SSE-S3, default) | Cloud provider | Lowest | Transparent. Protects against physical theft only |
| **Customer-managed (CMK)** | You, in the cloud KMS | Medium–high | You control the key policy, rotation, disabling, and audit |
| **BYOK** (Bring Your Own Key) | You generate it and import it into the KMS | High | Proof of key origin, for compliance |
| **HYOK / external key store** | You, outside the cloud (on-prem HSM) | Highest | The cloud must call your HSM. Adds latency and availability risk |

For sensitive data, use **customer-managed keys** at minimum. The key policy becomes a second authorization layer:
even a principal with `s3:GetObject` cannot read the object without `kms:Decrypt` on the key.

## Key hierarchy and granularity

- Use **separate keys per environment** (dev/staging/prod) and per **data domain or sensitivity level**, for
  example `kms/prod/finance-restricted`. This limits the blast radius and allows separate key policies.
- Do not create one key per object. Envelope encryption already gives each object its own data key.

## Lifecycle

1. **Generate** in the KMS/HSM, never on a laptop.
2. **Use** through narrowly scoped IAM: the pipeline role gets `Encrypt`/`GenerateDataKey`, consumers get
   `Decrypt`, and key administrators get neither.
3. **Rotate**: enable automatic rotation (yearly or more often). The KMS keeps old versions to decrypt existing
   data, and new data uses the new version.
4. **Revoke / disable**: disabling a key immediately blocks every decryption that depends on it.
5. **Destroy**: deleting a key makes the data permanently unreadable. Cloud KMSs enforce a waiting period
   (7–30 days). **Crypto-shredding** uses this on purpose, for example one key per tenant or per customer to
   honour deletion requests.

## Separation of duties

- **Key administrators** manage policies and rotation but cannot decrypt data.
- **Key users** (pipelines, analysts through the warehouse) can use keys but cannot change policies.
- Every `Decrypt` call is logged (CloudTrail, Azure Monitor, Cloud Audit Logs). Alert on unexpected callers or
  volume spikes.

## Example: AWS KMS key policy (excerpt)

```json
{
  "Sid": "AllowEtlToUseKey",
  "Effect": "Allow",
  "Principal": { "AWS": "arn:aws:iam::123456789012:role/etl-orders" },
  "Action": ["kms:GenerateDataKey", "kms:Decrypt"],
  "Resource": "*",
  "Condition": {
    "StringEquals": { "kms:ViaService": "s3.eu-west-1.amazonaws.com" }
  }
}
```

The `kms:ViaService` condition restricts use of the key to requests made through S3, so the role cannot call KMS
directly to decrypt arbitrary blobs.
