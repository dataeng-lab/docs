---
title: Audit & Monitoring
---

# Audit & Monitoring

Preventive controls eventually fail. Audit logs and monitoring are how you **detect** misuse, **investigate**
incidents, and **prove** compliance to auditors.

## What to log

| Source | Examples | Answers |
|---|---|---|
| **Cloud control plane** | AWS CloudTrail, Azure Activity Log, GCP Admin Activity | Who changed IAM, bucket policies, KMS keys, networks? |
| **Data access** | CloudTrail S3 data events, GCP Data Access logs, Azure Storage logs | Who read or deleted which objects? |
| **Warehouse / query engine** | Snowflake `ACCESS_HISTORY` / `QUERY_HISTORY`, BigQuery `INFORMATION_SCHEMA.JOBS` + audit logs, Databricks system tables (`system.access.audit`), Trino event listeners | Who queried which tables and columns, and how much data came back? |
| **Platform authorization** | Ranger audit, Lake Formation / Unity Catalog audit, Kafka authorizer logs | Which accesses were allowed or denied? |
| **Identity provider** | Okta / Entra ID sign-in logs | Logins, MFA failures, new devices, group changes |
| **Secrets & keys** | Vault audit device, KMS `Decrypt` events, Secrets Manager `GetSecretValue` | Who read which secret or used which key? |
| **Orchestration & CI/CD** | Airflow audit logs, Git/CI logs, Terraform plans | Who changed pipelines, permissions, or infrastructure? |

## Making logs useful

- **Centralise** logs in a dedicated, **separate security account/project** that platform admins cannot modify.
- Make them **immutable**: S3 Object Lock / WORM storage, log file integrity validation, restricted delete rights.
- **Retain** them according to policy and regulation, often one year online and longer in archive.
- **Normalise identities**: map service principals, warehouse users, and IdP identities to real owners, so an
  investigation can answer "who is `svc_etl_42`?".
- **Do not log sensitive data**: no secrets, no full PII payloads, no query results. Log metadata (who, what object,
  when, how many rows) instead.
- Make logs queryable: load audit logs into the lakehouse or a SIEM (Splunk, Sentinel, Chronicle, Elastic) and
  model them like any other dataset.

## What to alert on

Examples of high-signal detections for data platforms:

- Bucket or container made **public**, Block Public Access disabled, a bucket policy granting `*`.
- **Encryption or logging disabled**, or a KMS key scheduled for deletion or disabled.
- Use of **root / break-glass / account admin** roles.
- A **service account used interactively** (console login, from a new IP, or outside the pipeline's runtime).
- **Bulk reads or exports**: unusual bytes scanned, `COPY INTO` / `UNLOAD` to external locations, large
  downloads from BI tools.
- Access to **restricted-tag columns** by roles that rarely touch them.
- Spikes in **authorization denials** (someone probing) or in authentication failures.
- **Grants** of admin privileges or new external shares.
- New **secrets read** by an identity that never read them before.

Start with a few well-tuned alerts that someone actually responds to, rather than hundreds that get ignored.

### Example: detect large exports in Snowflake

```sql
SELECT user_name, role_name, query_type, rows_produced, bytes_scanned, start_time, query_text
FROM snowflake.account_usage.query_history
WHERE start_time > DATEADD(hour, -1, CURRENT_TIMESTAMP())
  AND (query_type IN ('UNLOAD', 'GET_FILES') OR rows_produced > 10000000)
ORDER BY bytes_scanned DESC;
```

## Posture management

Continuously check configuration against a baseline, rather than waiting for an incident:

- **CSPM / config rules**: AWS Config + Security Hub, Azure Defender for Cloud / Policy, GCP Security Command
  Center. Checks such as "S3 buckets encrypted with CMK", "no public RDS".
- **Policy as code** in CI: Checkov, tfsec/Trivy, OPA/Conftest on Terraform plans block insecure changes before
  they are deployed.
- **Access reviews**: quarterly reviews of who has access to restricted data, run by data owners, with evidence
  kept for auditors.
- **Data security posture management (DSPM)**: discover where sensitive data lives across clouds and who can reach
  it.

## Incident response for data platforms

Prepare a short runbook before you need it:

1. **Detect & triage**: what happened, which data, which identity, since when?
2. **Contain**: disable the user or service principal, revoke sessions and tokens, rotate exposed secrets, block
   network paths, disable the KMS key if needed.
3. **Investigate**: use audit logs to determine exactly what was accessed or exfiltrated, and preserve evidence.
4. **Eradicate & recover**: remove persistence (new users, keys, shares), restore data from immutable backups,
   and re-apply pending deletions.
5. **Notify**: legal, privacy, and customers as required (GDPR: 72 h to the authority).
6. **Learn**: post-mortem, new detections, and fixes to the controls that failed.

Test the runbook with tabletop exercises, for example "a cloud access key from the ingestion pipeline was found
on GitHub".
