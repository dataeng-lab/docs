# Microsoft Purview

Microsoft Purview is Microsoft's family of data governance, security and compliance tools. For a data engineer, the part that matters is data governance: scanning data sources, building a catalog with lineage and classifications, and managing data quality and access. The compliance side protects documents and email in Microsoft 365.

:::note
Azure Purview was renamed Microsoft Purview in 2022, when it merged with the Microsoft 365 compliance products. The governance experience has since moved to a new Purview portal, with the catalog reorganized as the **Unified Catalog**. You may still see the classic portal and older terms in existing setups.
:::

## Data Map

- The foundation: metadata about your data estate, kept up to date by **scans**.
- Register sources, then scan them on a schedule: Azure Storage and ADLS Gen2, Azure SQL, Synapse, Cosmos DB, Databricks (Unity Catalog), Fabric, SQL Server and other on-premises databases (through a self-hosted integration runtime), Amazon S3, Snowflake, Power BI and more.
- Scans extract schemas and apply **classifications** (built-in or custom patterns such as email address, IBAN, national ID). Sensitivity labels from Microsoft Purview Information Protection can be applied too.
- Organize sources in **collections**, which also control who can see and manage what.
- Uses a managed identity or credentials stored in Key Vault to read sources.

## Lineage

- Captured automatically from Data Factory, Synapse pipelines and Fabric, and from Databricks through Unity Catalog. Shows how a dataset was produced, column by column where supported.
- Useful for impact analysis ("what breaks if I change this table?") and audits.

## Unified Catalog

- Business-facing catalog on top of the Data Map: search, **glossary terms**, owners and experts, endorsement.
- **Governance domains** and **data products** group assets the way the business thinks about them, with owners and access policies.
- Users can request access to data products, routed to the owners for approval.
- **Data quality** rules and scores on assets, with alerts.
- Health views track governance coverage (assets without owners, unclassified data).

## Access policies

- Purview can push data owner and DevOps policies to some sources (for example Azure SQL and Azure Storage), so access is managed from the governance side. Coverage depends on the source; most teams still manage access in each platform (Unity Catalog, Fabric, Entra groups).

## Compliance and data security

The other half of Purview, mostly for Microsoft 365 data:

- **Information Protection:** sensitivity labels and encryption for files and email.
- **Data Loss Prevention (DLP):** policies that detect and block sensitive data leaving the organization.
- **Insider Risk Management, eDiscovery, audit and data lifecycle management** (retention policies).

## Practical advice

- Start with scans of your main lake and warehouse, then lineage from your pipelines. A glossary nobody maintains is worse than none.
- Assign owners per data product; governance fails without named people.
- See [Data governance tools and practices](../../../data/07-data-governance/01-tools-and-practices.md) for the general concepts.
