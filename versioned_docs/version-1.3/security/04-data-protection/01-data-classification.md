---
title: Data Classification
---

# Data Classification

You cannot protect what you do not know you have. Classification labels data by sensitivity, so that controls
(encryption, masking, retention, access) are applied consistently and automatically.

## A typical classification scheme

| Level | Description | Examples | Default controls |
|---|---|---|---|
| **Public** | Can be published | Product catalog, published reports | Integrity only |
| **Internal** | For employees, low impact if leaked | Aggregated KPIs, internal docs | Authenticated access |
| **Confidential** | Business-sensitive or personal data | Customer names, emails, orders, contracts | Role-based access, encryption at rest with CMK, audit |
| **Restricted** | Severe impact or regulated | Card numbers (PCI), health data, national IDs, credentials, precise location | Masking or tokenization, strict need-to-know, column-level encryption, detailed audit |

Keep it to 3–5 levels. More levels lead to inconsistent labelling.

## Types of sensitive data

- **PII (Personally Identifiable Information)**: *direct identifiers* (name, email, phone, national ID) and
  *quasi-identifiers* (birth date, postcode, gender). Quasi-identifiers can re-identify a person when combined:
  postcode + birth date + gender identifies most people.
- **Sensitive personal data** (GDPR "special categories"): health, biometrics, religion, political views, sexual
  orientation, ethnic origin.
- **Financial / PCI**: primary account number (PAN), CVV (never store it), bank details.
- **PHI (Protected Health Information)**: health data, covered by HIPAA in the US.
- **Secrets**: passwords, API keys, tokens. These belong in a secrets manager, never in tables.
- **Business confidential**: pricing, M&A, unreleased financials.

## Classifying in practice

1. **Tag at the column level** in the data catalog or warehouse (Unity Catalog tags, Snowflake object tagging,
   BigQuery policy tags, Lake Formation LF-Tags, Purview/Atlas classifications, DataHub/OpenMetadata tags).
2. **Discover automatically**: scan new tables with pattern and ML classifiers (Amazon Macie, Google Cloud DLP,
   Microsoft Purview, Snowflake `SYSTEM$CLASSIFY`, open-source tools such as Presidio). Have a data owner review
   the results.
3. **Classify at ingestion**: data contracts or schemas declare sensitivity for each field, so new columns arrive
   already tagged.
4. **Propagate through lineage**: a column derived from a restricted column inherits the restriction unless it
   is aggregated or anonymised.
5. **Drive policies from tags, not table names**: "mask every column tagged `pii.email` for roles without
   `pii_reader`". New tables are then protected as soon as they are tagged.

```sql
-- Snowflake: tag a column, then attach a masking policy to the tag
ALTER TABLE crm.customers MODIFY COLUMN email SET TAG governance.pii = 'email';
ALTER TAG governance.pii SET MASKING POLICY governance.mask_pii_string;
```

## Data minimisation

The safest sensitive data is data you do not hold.

- Do not ingest columns that no use case needs. Use `SELECT` lists, not `SELECT *`, from source systems.
- Drop or tokenise identifiers as early as possible, ideally in the raw/bronze layer.
- Prefer aggregates for analytics consumers.
- Apply **retention**: delete or archive data once its purpose is fulfilled (see
  [Privacy & Compliance](./04-privacy-compliance.md)).

## Zones and classification

Medallion and zone architectures map naturally to access levels:

| Zone | Content | Who can read |
|---|---|---|
| Landing / raw (bronze) | Unmodified source data, may contain all PII | Ingestion services, a few platform engineers |
| Cleaned (silver) | Validated, PII tokenised or masked where possible | Data engineers, domain teams |
| Curated (gold) | Business-ready, minimised, aggregated | Analysts, BI, data products |

Keep the raw zone the most restricted, even though people often treat it as a dumping ground.
