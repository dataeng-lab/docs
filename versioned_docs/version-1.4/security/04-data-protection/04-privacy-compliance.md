---
title: Privacy & Compliance
---

# Privacy & Compliance

Regulations turn security and privacy practices into legal obligations. Data engineers implement many of them
directly: retention, deletion, consent filtering, residency, and audit trails.

:::note
This page is a technical overview for engineers, not legal advice. Work with your privacy/DPO and compliance teams
on interpretation.
:::

## Main regulations and standards

| Regulation / standard | Scope | What it means for data engineering |
|---|---|---|
| **GDPR** (EU) / **UK GDPR** | Personal data of people in the EU/UK | Lawful basis and purpose limitation, minimisation, retention limits, data subject rights (access, erasure, portability), breach notification within 72 h, restrictions on transfers outside the EU |
| **CCPA / CPRA** (California) | Personal information of California residents | Right to know and delete, opt-out of sale/sharing |
| **HIPAA** (US) | Protected Health Information | Access controls, audit, encryption, business associate agreements with vendors |
| **PCI DSS v4** | Payment card data | Never store CVV, protect the PAN (tokenise or encrypt), segment the cardholder data environment, quarterly scans, logging |
| **SOC 2** | Service organisations (audit framework) | Evidence of access reviews, change management, monitoring, encryption |
| **ISO/IEC 27001** | Information security management system | Risk-based controls, asset inventory, policies |
| **NIS2 / DORA** (EU) | Critical sectors / financial entities | Incident reporting, resilience testing, third-party risk |

## Privacy by design in pipelines

- **Purpose limitation**: record *why* each dataset exists. Do not reuse personal data for unrelated purposes
  without a lawful basis.
- **Minimisation**: ingest only needed fields. Tokenise or drop identifiers early (see
  [Data Classification](./01-data-classification.md)).
- **Consent and opt-outs**: join against a consent table and filter out users who withdrew consent, for example
  for marketing analytics. Make this filter part of the shared model, not something each analyst has to remember.
- **Retention**: define retention for each dataset and enforce it automatically (lifecycle rules, scheduled
  deletes, partition expiry). "Keep forever" is not a retention policy.
- **Residency**: keep EU personal data in EU regions when required. Check where backups, logs, and SaaS tools
  store data.

## The right to erasure in a data lake

Deleting one person's data is easy in an OLTP database and hard in an analytical platform: it may sit in
immutable Parquet files, Kafka topics, backups, ML features, and downstream extracts.

### Strategies

1. **Avoid storing direct identifiers in analytical storage**: tokenise at ingestion. Erasure then means deleting
   the token mapping in one place, so the remaining data no longer identifies the person.
2. **Crypto-shredding**: encrypt each subject's (or tenant's) data with its own key. Deleting the key makes the
   data unreadable everywhere, including in backups.
3. **Use table formats that support row-level deletes**: Delta Lake, Apache Iceberg, and Apache Hudi.

```sql
-- Iceberg / Delta: delete the subject's rows
DELETE FROM silver.events WHERE user_id = 'u-12345';
```

   A `DELETE` only writes new files or delete files. **The old data files are still physically present** until
   old snapshots are expired and orphan files are removed:

```sql
-- Iceberg (Spark procedures)
CALL catalog.system.rewrite_data_files('silver.events');  -- apply delete files
CALL catalog.system.expire_snapshots('silver.events', TIMESTAMP '2026-12-01 00:00:00');
CALL catalog.system.remove_orphan_files(table => 'silver.events');

-- Delta Lake
VACUUM silver.events RETAIN 168 HOURS;
```

   Time travel is a feature for recovery, but it works against erasure. Align snapshot retention with your
   deletion SLA (for example, 30 days).
4. **Keep a deletion register**: a table of erasure requests that pipelines apply on every run, so that
   reprocessing or backfills do not bring deleted data back.
5. **Kafka**: use **compacted topics with tombstones** for keyed entity data, and short retention for raw event
   topics.

### Where else to look

Backups (document the restore-then-reapply-deletions procedure), staging and temp tables, ML training sets and
feature stores, BI extracts and caches, logs, and exports already sent to third parties.

## Breach readiness

- Know where personal data lives (catalog + classification) so that you can scope an incident quickly.
- Keep audit logs that show *who accessed what*, retained long enough for investigations (often one year or
  more).
- GDPR requires notifying the authority within **72 hours** of becoming aware of a breach. Practise the process.

## Data Protection Impact Assessment (DPIA)

Required under GDPR for high-risk processing (large-scale sensitive data, profiling, new technologies). Engineers
contribute the data flow, the controls (encryption, access, retention), and the residual risks. This is the same
material as a [threat model](../01-fundamentals/02-threats-and-threat-modeling.md), so reuse it.
