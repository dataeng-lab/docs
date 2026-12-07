---
title: Governance Tools and Practices
---

# Governance Tools and Practices

This page walks through the main practices of data governance and the kinds of tools that support them.

## Classification and policies

### Infotypes and data classes

An **infotype** is a specific kind of data element: an email address, a name, a social security number, a
credit card number.

A **data class** groups infotypes that must be treated the same way. Policies are then written for the data
class, not for every individual infotype. For example, email, postal address and zip code can all belong to
one class that is visible only to privileged users and retained for 30 days.

Data classes are usually organized by sensitivity:

```text
Restricted
 ├── PII (Personally Identifiable Information): email, name, ssn
 └── PHI (Protected Health Information): treatment_details
Sensitive
 └── Financial: bank_account, credit_card_number
Unrestricted
 └── car_details
```

![Example of data classes grouping infotypes](./img/data-class.png)

Keep the number of classes small. Too many classes become impossible to apply consistently. Data classes
are usually maintained by a **central team** (often with legal and security), because they directly affect
regulatory compliance.

### The policy book

An organization must be able to answer the question *"What kind of data do we process, and what are we
allowed to do with it?"* The answer is written down in a **policy book**. For each data class, it specifies:

- **who** can access it, inside or outside the organization,
- the **retention period**: how long the data is kept before it is deleted,
- **residency rules**: in which countries or regions the data may be stored and processed,
- **allowed uses**: for example, fine for aggregated analytics, not allowed for training machine learning
  models, not allowed to be shared with partners,
- any other organization-specific rules.

A policy only matters if it is enforced. The goal is to turn the policy book into technical controls: access
policies, automatic deletion jobs, masking rules.

## Discovering sensitive data

You can't protect data you don't know you have. Sensitive data ends up in unexpected places: a free-text
comment field containing phone numbers, a CSV export left in a bucket.

**Data discovery and classification tools** scan storage and databases, detect infotypes using patterns and
machine learning, and tag them automatically:

- **Google Cloud Sensitive Data Protection** (formerly Cloud DLP),
- **Amazon Macie**, for data in S3,
- **Microsoft Purview**, for Azure and hybrid environments.

They can also **de-identify** data, by masking, tokenizing or redacting sensitive values, so it can be used
safely for analytics.

## Data catalog and metadata management

**Metadata** is "data about data": the schema of a table, its description, its owner, when it was last
updated, how it is classified, and which tables it is built from.

A **data catalog** collects this metadata in one searchable place. It answers:

- What data exists, and where?
- What does this column mean?
- Who owns this table, and who should I ask about it?
- Is this dataset certified for use in reports?

Examples include **Unity Catalog**, **AWS Glue Data Catalog**, **Google Dataplex**, **Microsoft Purview**,
**DataHub**, **OpenMetadata** and **Collibra**. Catalogs work best when most metadata is collected
automatically from the platform, and people only add what machines can't know: business meaning and
ownership.

## Data profiling

**Profiling** examines a dataset to understand its actual content: the number of rows, the share of nulls,
distinct values, min and max, value distributions, detected patterns.

It is the first step before using a new source and before writing quality rules, because it shows what the
data really looks like, rather than what the documentation says.

## Data quality

Good data quality management makes data **measurably** trustworthy. Quality is usually assessed along a few
dimensions:

| Dimension | Question | Example check |
|---|---|---|
| **Completeness** | Is any data missing? | `customer_id` is never null |
| **Validity** | Does it respect the expected format and rules? | `email` matches a pattern, `amount >= 0` |
| **Uniqueness** | Are there duplicates? | `order_id` is unique |
| **Consistency** | Does it agree with other data? | Every `order.customer_id` exists in `customers` |
| **Accuracy** | Does it reflect reality? | Totals match the source system |
| **Timeliness** | Is it fresh enough? | The table was updated in the last 2 hours |

In practice:

- **Write quality checks as code** and run them in the pipeline, with tools such as Great Expectations, Soda,
  dbt tests, or Delta Live Tables expectations.
- **Decide what happens when a check fails**: stop the pipeline, quarantine the bad rows, or only alert.
- **Publish quality results** next to the data in the catalog, so users can see whether it is fit for their
  purpose.

## Data lineage

**Lineage** shows how data flows and transforms across the organization: which sources feed a table, which
jobs transform it, and which dashboards and models depend on it.

Lineage helps teams to:

- **assess trust**: understand where a dashboard's numbers come from and how reliable those sources are,
- **analyze impact**: know exactly what will break before changing or dropping a column,
- **debug faster**: trace a wrong number back to the job or source that introduced it,
- **protect sensitive data**: follow PII through the pipelines and detect when it reaches a system where it
  shouldn't be,
- **support audits**: show regulators how a reported figure was produced.

Lineage is usually visualized as a graph, ideally at the **column** level rather than just the table level.
The more advanced tools also track lineage **over time**: not only what feeds a dashboard today, but what fed
it last quarter, and how that changed.

Lineage should be captured **automatically** from query logs and pipeline runs (for example with the
OpenLineage standard) rather than documented by hand, because manual lineage goes out of date immediately.

## Access control and encryption

### Access control

- **Least privilege**: grant only the access each person or service needs, nothing more.
- **Role-based access control (RBAC)**: grant permissions to roles (analyst, finance) rather than to
  individuals.
- **Attribute- or tag-based access control**: write policies on classifications ("only the HR group can read
  columns tagged PII"), so new tables are protected as soon as they are classified.
- **Fine-grained controls**: row-level filters (each country sees only its own data) and column masking (show
  only the last 4 digits of a card number).
- **Audit logs**: record who accessed what, and review them.

### Encryption

Encryption adds a layer of protection: even if storage is compromised, the data can't be read without the
key.

- **Encryption in transit** (TLS) protects data moving over the network.
- **Encryption at rest** protects data stored on disks and in object storage. Most cloud services enable it
  by default.
- **Key management**: keys are stored in a dedicated service (AWS KMS, Azure Key Vault, Google Cloud KMS),
  rotated regularly, and their use is logged. **Customer-managed keys** give you control over who can use
  the keys, and the ability to revoke them.
- **Crypto-shredding**: encrypt each customer's data with its own key, then delete the key to make their data
  unreadable everywhere at once. This is useful for honoring deletion requests under GDPR.
