---
title: Security Principles
---

# Security Principles

## The CIA triad

Every security control protects one or more of three properties:

| Property | Meaning | Data engineering example |
|---|---|---|
| **Confidentiality** | Only authorised parties can read the data | Encrypting a customer table, restricting the raw zone to the ingestion service |
| **Integrity** | Data is not altered, whether by accident or on purpose | Checksums on transferred files, immutable audit tables, signed artifacts |
| **Availability** | Data and systems are there when needed | Replication, backups, protection against ransomware and accidental `DROP TABLE` |

Some frameworks add **authenticity** (data comes from who it claims to come from) and **non-repudiation** (an
actor cannot deny an action, which in practice means audit logs).

## Core principles

### 1. Least privilege

Give every identity, human or machine, only the access it needs, and only for as long as it needs it.

- A Spark job that writes to `silver.orders` should not be able to read `raw.payments`.
- Prefer read-only roles for analysts. Grant write access per schema, not per warehouse.
- Watch for **privilege creep**: people change teams and keep their old permissions. Schedule access reviews.
- Avoid granting "just in case" permissions. Use temporary elevation (just-in-time access) instead.

### 2. Defense in depth

Stack independent layers so that no single failure exposes data:

```
network isolation → authentication → authorization → encryption → masking → audit
```

If an attacker steals a database password, network policies should still block them, and an encrypted column
should still be unreadable without the key.

Related ideas: **no single point of failure**, and **fail safe**. When a control fails, it should deny access
rather than allow it. For example, a policy engine that cannot be reached should block queries.

### 3. Separation of duties

No single person or identity controls a sensitive process from start to finish.

- The person who requests access cannot approve it.
- Whoever administers KMS keys should not also have read access to the data those keys protect.
- Production deployments of pipelines go through review and CI, not a developer's laptop.

### 4. Secure by design and by default

Security is designed in from the start, not added afterwards.

- New buckets are private and encrypted by default.
- New tables are classified when they are created.
- Templates and pipeline scaffolding ship with secrets management and logging already wired in.

### 5. Keep it simple

Complex access models are hard to audit, and anything hard to audit eventually gets misconfigured. Prefer a few
well-understood roles over hundreds of one-off grants. Manage permissions as code (Terraform, SQL migrations)
so that every change is reviewed and versioned.

### 6. Zero trust

"Never trust, always verify." Being inside the corporate network or VPC gives no access by itself. Every request
is authenticated, authorised, and encrypted, including traffic between internal services such as Spark
executors and Kafka brokers.
