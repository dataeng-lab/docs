# Encryption

There are three places to encrypt data, and they protect against different things. Most designs use more than one.

## In transit

- TLS (HTTPS) between the client and the service, or between services. It protects against eavesdropping and man-in-the-middle attacks.
- AWS public API endpoints are all HTTPS. Enforce TLS on your own resources, for example with a bucket policy condition on `aws:SecureTransport`, or an HTTPS listener on the load balancer.
- **AWS Certificate Manager (ACM)** issues free public TLS certificates and renews them automatically for ELB, CloudFront and API Gateway. See [Security services](./08-common-security-tools.md#aws-certificate-manager-acm).

## At rest, server-side

- The service encrypts data when it writes it to disk and decrypts it when it reads it back. This is transparent to your app.
- Keys come from [KMS](./04-kms.md), or are managed by the service itself.
- It protects against someone getting hold of the physical disk or a backup. It does **not** protect against a principal who has read permission, because the service decrypts for them.
- Many services now encrypt by default (S3, DynamoDB, CloudTrail logs). Others need it turned on at creation (RDS, and EBS unless account-level default encryption is set).

## Client-side

- You encrypt before sending, so AWS only ever stores ciphertext and can never read it.
- You manage the keys and the crypto, usually with the AWS Encryption SDK or the S3 Encryption Client.
- Use it when the data must stay unreadable even to the storage service.

## S3 options at a glance

| Option | Who manages the key | Notes |
|---|---|---|
| SSE-S3 | S3 | AES-256. Default for all new objects. |
| SSE-KMS | KMS (AWS managed or customer managed key) | Key usage is audited in CloudTrail, and access needs KMS permissions too. Subject to KMS quotas; use Bucket Keys. |
| DSSE-KMS | KMS | Two layers of encryption, for compliance rules that require it. |
| SSE-C | You supply the key with every request | S3 doesn't store the key. HTTPS required. |
| Client-side | You | S3 stores only ciphertext. |

Details are in the [S3 notes](../02-Storage/00-S3.md).
