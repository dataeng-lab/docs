---
title: Masking, Tokenization & Anonymisation
---

# Masking, Tokenization & Anonymisation

Encryption protects data from people who do not have the key. Analytics needs something different: let people
**work with** data without seeing raw sensitive values. These are the **de-identification** techniques.

## Overview

| Technique | Reversible? | Keeps format / joinability | Typical use |
|---|---|---|---|
| **Dynamic masking** | Data unchanged. Masked at query time per role | Format usually kept | Analysts see `j***@example.com`, support sees the full value |
| **Static masking** | No (masked copy) | Configurable | Non-production copies for dev/test |
| **Tokenization** | Yes, by authorised services only | Yes: format-preserving and deterministic | Card numbers (PCI), national IDs, join keys |
| **Encryption** | Yes, with the key | Not without FPE | Restricted fields that some consumers must decrypt |
| **Pseudonymisation (keyed hash)** | No, but re-linkable by whoever holds the key | Deterministic, so joinable | Stable user IDs across datasets |
| **Generalisation / aggregation** | No | No | Age bands, postcode prefix, counts |
| **Anonymisation** | No (by design) | No | Open data, sharing outside the company |
| **Synthetic data** | No | Statistical properties kept | Test data, ML prototyping |

## Data masking

### Dynamic masking

The stored data is unchanged. A **policy** rewrites the value at query time depending on who is asking.
Supported natively by Snowflake, BigQuery (data masking with policy tags), Databricks Unity Catalog (column masks),
SQL Server/Azure SQL, Redshift, Trino/Starburst, and Apache Ranger.

```sql
-- Snowflake
CREATE MASKING POLICY governance.mask_email AS (val STRING) RETURNS STRING ->
  CASE
    WHEN IS_ROLE_IN_SESSION('PII_READER') THEN val
    ELSE REGEXP_REPLACE(val, '^[^@]+', '*****')
  END;

ALTER TABLE crm.customers MODIFY COLUMN email SET MASKING POLICY governance.mask_email;
```

```sql
-- Databricks Unity Catalog
CREATE FUNCTION governance.mask_email(email STRING)
  RETURN CASE WHEN is_account_group_member('pii_readers') THEN email ELSE '***redacted***' END;

ALTER TABLE crm.customers ALTER COLUMN email SET MASK governance.mask_email;
```

Common masking functions: full redaction (`NULL` / `***`), partial (last 4 digits of a card), date truncation (keep
only the year), or a hash for joinability.

### Static masking

Produces a **masked copy**, usually to populate dev/test environments. Never copy production PII into lower
environments. Use static masking or synthetic data instead. Keep referential integrity (the same input gives the
same masked output across tables) so that test joins still work.

## Tokenization

Tokenization replaces a sensitive value with a **token** that has no mathematical relationship to it. The
original can only be recovered through the tokenization service.

```
4111 1111 1111 1111  ──tokenize──►  4929 8812 0034 1111   (same format, last 4 kept)
```

- **Vault-based tokenization**: a secure database maps token ↔ value. Simple and strong, but the vault becomes a
  critical, high-volume dependency.
- **Vaultless tokenization**: tokens come from a cryptographic algorithm with a secret key, usually
  **format-preserving encryption (FPE, NIST FF1/FF3-1)**. There is no lookup table, so it scales better. The
  key must still be protected in an HSM.

Why data teams like tokenization:

- **Deterministic tokens are joinable**: the same card number always gives the same token, so analysts can
  count distinct customers or join datasets without ever seeing the real value.
- **Scope reduction**: under PCI DSS, systems that only store tokens can fall out of audit scope, which can mean
  the whole data lake.
- **Format preservation**: tokens pass existing schema validations (length, Luhn check, character set).

Tools: HashiCorp Vault (Transform secrets engine), Protegrity, Thales CipherTrust, Skyflow, VGS, cloud DLP
de-identification (Google Cloud DLP, AWS with custom Lambdas).

Tokenise **at ingestion**, before data lands in the lake, so that raw PII never reaches analytical storage.
Detokenisation is then a rare, audited operation (for example, a customer-service lookup).

## Pseudonymisation vs. anonymisation (GDPR)

- **Pseudonymised data**: identifiers are replaced, but the data can still be linked to a person with additional
  information (a token vault, an HMAC key). **It is still personal data** under GDPR, though a recognised
  safeguard.
- **Anonymised data**: no one can reasonably re-identify individuals. It falls **outside GDPR**, but true
  anonymisation is hard:
  - Removing names is not enough. Quasi-identifiers (postcode, birth date, gender) re-identify people.
  - **k-anonymity**: every record is indistinguishable from at least *k−1* others on quasi-identifiers. Achieved
    by generalising (age → age band) and suppressing rare values.
  - **l-diversity / t-closeness**: also require diversity of sensitive values within each group.
  - **Differential privacy**: add calibrated noise to aggregate results so that no individual's presence can be
    inferred. Used for published statistics (Google, Apple, the US Census). Libraries: OpenDP, Google DP, PipelineDP.
  - Hashing identifiers without a secret is **not** anonymisation: it can be brute-forced.

## Choosing a technique

- Analysts need to **count/join** but not see the value → **deterministic tokenization** or a **keyed hash**.
- Some roles need the real value, others do not → **dynamic masking** (plus row-level security).
- A specific consumer must decrypt a field → **field-level encryption** with a key only they can use.
- Data leaves the company or goes to open data → **aggregation, generalisation, differential privacy**.
- Dev/test environments → **static masking** or **synthetic data**.
