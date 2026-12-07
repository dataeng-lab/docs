---
title: Data Governance
---

# Data Governance

**Data governance** is the set of rules, roles and tools that make sure an organization's data is
**high-quality**, **secure**, **compliant**, and **usable**. Its purpose is simple: to make people trust the
data enough to use it.

Without governance, the same questions keep coming back: *Which table is the right one? Can I use this
customer data for marketing? Why don't these two reports agree? Who changed this?*

## What governed data looks like

Governed data is:

- **Secure**: only authorized people and systems can access it, and only in authorized ways.
- **Auditable**: every access and every change is logged, so you can answer "who did what, and when?"
- **Compliant**: its collection, storage and use respect regulations such as GDPR, HIPAA or PCI DSS, and the
  organization's own policies.
- **Discoverable**: people can find it, understand what it means, and know who owns it.
- **Of known quality**: it is validated, and its quality is measured rather than assumed.

## The building blocks

| Area | Question it answers | Page section |
|---|---|---|
| **Classification and policies** | What kind of data do we have, and what are we allowed to do with it? | [Classification and policies](./01-tools-and-practices.md#classification-and-policies) |
| **Discovery** | Where is sensitive data stored? | [Discovering sensitive data](./01-tools-and-practices.md#discovering-sensitive-data) |
| **Catalog and metadata** | What data exists, what does it mean, and who owns it? | [Data catalog](./01-tools-and-practices.md#data-catalog-and-metadata-management) |
| **Data quality** | Can this data be trusted? | [Data quality](./01-tools-and-practices.md#data-quality) |
| **Lineage** | Where does this data come from, and what depends on it? | [Data lineage](./01-tools-and-practices.md#data-lineage) |
| **Access control and encryption** | Who can see it, and is it protected if storage is compromised? | [Access and encryption](./01-tools-and-practices.md#access-control-and-encryption) |

## Roles

Governance is mostly about people. Common roles:

- **Data owner**: a business person accountable for a dataset. They decide who may use it and for what.
- **Data steward**: maintains definitions, metadata and quality rules for a domain on a daily basis.
- **Data custodian**: usually an engineering or platform team. They implement the technical controls:
  storage, access, backups and encryption.
- **Data consumers**: analysts, scientists and applications, who must follow the policies.

## Start small

Governance programs fail when they try to document everything up front. A better approach:

1. Start with the most sensitive or most used data.
2. Define a small set of data classes and policies.
3. Automate what you can: classification scanning, access policies, quality checks, lineage capture.
4. Build governance into the platform, so that the compliant way is also the easiest way.
