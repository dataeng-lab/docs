# Key Management Service (KMS)

KMS creates and stores encryption keys and performs cryptographic operations with them. The key material never leaves KMS's HSMs in plaintext. Most AWS services (S3, EBS, RDS, DynamoDB, Secrets Manager...) encrypt with KMS keys, and every use of a key is logged in [CloudTrail](./06-cloudTrail.md).

## Key ownership

| Type | Who controls it | Visible in your account | Cost | Use when |
|---|---|---|---|---|
| AWS owned | AWS, shared across accounts | No | Free | You just need "encrypted at rest" |
| AWS managed (`aws/s3`, `aws/ebs`...) | AWS, one per service per account | Yes, read-only | No monthly fee | Default service encryption, with auditing |
| Customer managed | You | Yes | Monthly fee per key + requests | You need your own key policy, rotation control, cross-account use, or the ability to disable the key |

## Key types

- **Symmetric** (AES-256-GCM): the default. A single key encrypts and decrypts, and you only use it through the KMS API. This is what AWS services use.
- **Asymmetric** (RSA, ECC): a public/private key pair. You can download the public key, so someone outside AWS can encrypt data or verify a signature.
- **HMAC**: generate and verify message authentication codes.

## Envelope encryption

KMS encrypts at most 4 KB directly. For real data:

1. Call `GenerateDataKey`. KMS returns a data key in two forms: plaintext and encrypted under your KMS key.
2. Encrypt the data locally with the plaintext data key, then throw that plaintext away.
3. Store the encrypted data key next to the data.
4. To decrypt, send the encrypted data key to KMS (`Decrypt`), get the plaintext key back, and decrypt locally.

This is what S3, EBS and the AWS Encryption SDK do behind the scenes. Large data never crosses the network to KMS.

## Access control

- Every key has a **key policy**, the primary control. If the key policy doesn't allow the account to use IAM, IAM policies have no effect on that key.
- **Grants** give temporary, programmatic permissions (services such as EBS use them).
- Cross-account use: the key policy must allow the other account, and that account's IAM policy must allow the principal.

## Rotation and lifecycle

- **Automatic rotation** for customer managed symmetric keys: off by default. When you turn it on, the period is yearly by default and configurable from 90 days to 7 years. On-demand rotation is also possible. Old key material is kept, so old data can still be decrypted. The key ID doesn't change.
- AWS managed keys rotate every year automatically.
- **Deletion** is scheduled with a 7 to 30 day waiting period (30 by default), because once a key is deleted, data encrypted with it can't be recovered. Disable the key first if you're unsure.

## Other features

- **Multi-Region keys**: the same key material and ID in several Regions. You can encrypt in one Region and decrypt in another without re-encrypting. Useful for global tables and DR.
- **Imported key material (BYOK)** and **custom key stores** (backed by CloudHSM or an external key manager) for strict compliance needs.

## Gotchas

- KMS has per-account, per-Region **request quotas**. Heavy S3 traffic with SSE-KMS can hit them; turn on S3 Bucket Keys to cut KMS calls.
- Keys are regional, unless they are Multi-Region keys. Copying an encrypted snapshot to another Region means re-encrypting it with a key in that Region.
- Disabling or deleting a key breaks every resource encrypted with it.
