---
sidebar_position: 0
title: Security for Data Engineers
---

# Security for Data Engineers

Data platforms gather an organisation's most valuable and most regulated information in one place. That
concentration makes them a prime target: one leaked access key, one over-privileged service account, or one
public bucket can expose millions of records. Security cannot be bolted on by another team afterwards. It is
part of designing pipelines, storage layouts, and access models.

## Where security applies in the data lifecycle

| Stage | Typical risks | Main controls |
|---|---|---|
| **Ingestion** | Credentials leaked in connectors, unencrypted transfers, poisoned input | Secrets management, TLS/mTLS, input validation, SFTP instead of FTP |
| **Storage** | Public buckets, unencrypted disks, everyone can read the raw zone | Encryption at rest (KMS), bucket policies, data classification, zone-based access |
| **Processing** | Over-privileged jobs, secrets in logs, shared cluster credentials | Least-privilege service identities, Kerberos/IAM roles, log scrubbing |
| **Serving** | Analysts see PII they do not need, data exfiltration through BI/APIs | Row/column-level security, masking, tokenization, API authentication |
| **Operations** | No audit trail, nobody notices abnormal access | Audit logging, monitoring and alerting, access reviews |

## How this section is organised

1. **Fundamentals**: principles (least privilege, defense in depth, CIA) and threat modeling for pipelines.
2. **Identity & Access**: how people and services prove who they are (Kerberos, LDAP, OAuth2/OIDC, SSO)
   and how access is granted (RBAC, ABAC).
3. **Cryptography**: symmetric and asymmetric encryption, hashing, key management, TLS and PKI.
4. **Data Protection**: classification, encryption at rest, masking and tokenization, privacy regulations.
5. **Secrets Management**: keeping credentials out of code, rotation, and dynamic secrets with Vault.
6. **Platform Security**: networks, Spark/Hadoop, Kafka, warehouses and lakehouses, data APIs.
7. **Governance & Audit**: audit logs, monitoring, and a security checklist for data pipelines.
