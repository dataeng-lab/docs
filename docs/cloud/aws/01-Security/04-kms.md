# Key Management Service (KMS)

- Fully managed data protection service
- Creates and manages the keys used to encrypt data
- Uses IAM for authorization
- Key usage auditable with [CloudTrail](./06-cloudTrail.md)
- Built into most AWS services (EBS, S3, ...)
- Keys
  - AWS-owned keys
  - AWS-managed keys
  - Customer-managed keys
- Key Types
  - Symmetric (AES-256 keys)
  - Asymmetric (RSA & ECC key pairs)
