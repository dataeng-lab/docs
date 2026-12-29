# Certifications

Microsoft's Azure certifications are a reasonable way to structure learning, and the study guides on Microsoft Learn list exactly what each exam covers. Exams change often (skills outlines are updated several times a year, and exams get retired), so always check the current study guide before you start.

## Relevant exams

| Exam | Certification | Level | Covered in these notes |
|---|---|---|---|
| **AZ-900** | Azure Fundamentals | Fundamentals | [Basics](./00-basics.md), [Entra ID](./01-Identity-Security/00-entra-id.md), [Governance](./08-Management-Governance/01-governance.md), [VMs](./03-Compute/00-virtual-machines.md), [VNets](./04-Network/00-vnet.md), [Storage](./02-Storage/00-storage-account.md) |
| **DP-900** | Azure Data Fundamentals | Fundamentals | [Storage](./02-Storage/00-storage-account.md), [Cosmos DB](./05-Databases/01-cosmos-db.md), [Data Factory](./06-Analytics/00-data-factory.md), [Fabric](./06-Analytics/03-microsoft-fabric.md) |
| **AZ-104** | Azure Administrator Associate | Associate | Identity, governance, storage, compute, networking and monitoring sections |
| **DP-700** | Fabric Data Engineer Associate | Associate | [Fabric](./06-Analytics/03-microsoft-fabric.md), [Data Factory](./06-Analytics/00-data-factory.md), [Data Lake Storage](./02-Storage/02-data-lake-gen2.md) |
| **DP-600** | Fabric Analytics Engineer Associate | Associate | [Fabric](./06-Analytics/03-microsoft-fabric.md) |
| **AI-900 / AI-102** | AI Fundamentals / AI Engineer Associate | Fundamentals / Associate | [AI services](./10-ai.md) |

:::note
**DP-203** (Azure Data Engineer Associate, built around Synapse, Data Factory, Databricks and Stream Analytics) was retired on March 31, 2025. Its replacement for data engineers is **DP-700**, which is built on Microsoft Fabric. Existing DP-203 certifications can no longer be renewed.
:::

## Tips

- Fundamentals certifications (AZ-900, DP-900, AI-900) don't expire. Associate certifications must be renewed every year with a free online assessment on Microsoft Learn.
- Do the free Microsoft Learn paths and the practice assessment for each exam; they match the question style better than most third-party material.
- Get hands-on: a free account or a sandbox subscription is enough to build every lab in AZ-900 and DP-900.

## Facts that come up often in the fundamentals exams

- The **consumer is always responsible** for data, devices, and accounts and identities, whatever the service model. The provider is always responsible for physical hosts, network and datacenters. See [Basics](./00-basics.md).
- CapEx is up-front spending on physical infrastructure; OpEx is paying for services as you use them. Cloud shifts spending from CapEx to OpEx.
- **RPO** is how much data you can afford to lose, measured in time (for geo-replicated storage, the lag between the last write in the primary region and the last write replicated to the secondary). **RTO** is how long you can be down.
- Policies and locks are inherited down the hierarchy; tags are not.
- Data types: structured (fixed schema, relational tables), semi-structured (JSON, XML, Parquet with nested fields), unstructured (images, video, free text).
- OLTP systems handle many small reads and writes with ACID transactions; OLAP and data warehouses serve large read-heavy analytical queries over historical data, often on denormalized schemas.
- Data roles in DP-900: database administrator (operates and secures databases), data engineer (builds pipelines and data stores), data analyst (models and visualizes data).
