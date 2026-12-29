---
title: Data Pipeline Security Checklist
---

# Data Pipeline Security Checklist

Use this checklist when designing a new pipeline or reviewing an existing one. Each item links to the page that
explains it.

## Design

- [ ] Data flow drawn, with trust boundaries; [threat model](../01-fundamentals/02-threats-and-threat-modeling.md) reviewed
- [ ] Every source field is needed; unused PII is not ingested ([minimisation](../04-data-protection/01-data-classification.md#data-minimisation))
- [ ] Datasets and columns are [classified](../04-data-protection/01-data-classification.md) and tagged in the catalog
- [ ] Data owner identified; retention period defined
- [ ] Lawful basis, consent filtering and residency requirements checked with privacy ([compliance](../04-data-protection/04-privacy-compliance.md))

## Identity & access

- [ ] The pipeline runs under its **own** service identity, not a person's and not a shared account
- [ ] Workload identity / IAM roles instead of static keys where the platform supports it
- [ ] Least privilege: read only its sources, write only its target schemas/prefixes
- [ ] Humans access outputs through roles mapped from IdP groups ([access control](../06-platform-security/04-warehouse-lakehouse-access-control.md))
- [ ] Row/column policies or masking applied to sensitive columns
- [ ] Raw/bronze zone restricted to the ingestion service and a few platform engineers

## Secrets

- [ ] No secrets in code, notebooks, images, Helm values or Terraform variables ([secrets management](../05-secrets-management/01-secrets-management.md))
- [ ] Secrets injected at runtime from a secrets manager; rotation configured
- [ ] Short-lived or [dynamic credentials](../05-secrets-management/02-vault-dynamic-secrets.md) where possible
- [ ] Secret scanning enabled in the repository and CI
- [ ] Logs and error messages do not print credentials or connection strings

## Encryption

- [ ] TLS on every connection, **with certificate verification** ([TLS](../03-cryptography/02-tls-pki.md))
- [ ] Storage encrypted at rest with customer-managed keys for confidential/restricted data ([encryption at rest](../04-data-protection/02-encryption-at-rest.md))
- [ ] Restricted fields tokenised or encrypted at the column level ([tokenization](../04-data-protection/03-tokenization-masking.md))
- [ ] Temporary files, spill, backups and exports also encrypted
- [ ] Separate KMS keys per environment / sensitivity; key admins ≠ data readers ([key management](../03-cryptography/03-key-management.md))

## Network

- [ ] No public endpoints for databases, brokers or buckets ([network security](../06-platform-security/01-network-security.md))
- [ ] Private endpoints to cloud services; egress restricted
- [ ] File exchange with partners over SFTP (never FTP), one account per partner
- [ ] Kafka listeners use `SSL`/`SASL_SSL` with ACLs ([Kafka security](../06-platform-security/03-kafka-security.md))

## Code & supply chain

- [ ] Queries parameterised; no SQL built from untrusted input ([API security](../06-platform-security/05-api-web-security.md))
- [ ] Dependencies pinned and scanned; images scanned and minimal
- [ ] Deployed through CI/CD with review; no manual changes in production
- [ ] Infrastructure and permissions managed as code, with policy checks (Checkov/OPA)
- [ ] Dev/test use masked or synthetic data — never production PII

## Operations

- [ ] Audit logs enabled for data access and admin actions, shipped to a central immutable store ([audit](./01-audit-monitoring.md))
- [ ] Alerts on public exposure, bulk export, unusual service-account use
- [ ] Retention and deletion jobs automated (lifecycle rules, snapshot expiry, `VACUUM`)
- [ ] Erasure requests propagate to this pipeline's outputs
- [ ] Backups tested and protected from the pipeline's own credentials
- [ ] Access reviewed periodically; incident runbook knows this pipeline's owner and secrets
