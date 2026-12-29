# Google Cloud certifications

These notes started as preparation for the Professional Data Engineer exam. The table maps the main certifications to the pages that cover them. Exam guides change over time, so check the current guide on the Google Cloud certification site before you study.

| Certification | Level | What it tests | Pages to read |
|---|---|---|---|
| Cloud Digital Leader | Foundational | Cloud concepts and Google Cloud products for non-engineers | [Basics](./00-basics.md) |
| Associate Cloud Engineer | Associate | Deploying and operating projects: IAM, Compute Engine, GKE, networking, `gcloud` | [Basics](./00-basics.md), [IAM](./01-Security/00-iam.md), [Compute Engine](./03-Compute/00-compute-engine.md), [GKE](./03-Compute/01-gke.md), [VPC](./04-Network/00-vpc.md), [Tools](./09-Deployment/02-tools.md) |
| Professional Cloud Architect | Professional | Designing secure, reliable, cost-effective solutions; case studies | All sections, especially [Load balancing](./04-Network/01-load-balancing-cdn.md), [Choosing a database](./05-Databases/00-choosing-a-database.md), [Governance](./08-Operations-Governance/01-governance.md) |
| Professional Data Engineer | Professional | Designing and running data pipelines, storage, analytics and data governance | [BigQuery](./06-Analytics/00-bigquery.md), [Pub/Sub](./06-Analytics/01-pubsub.md), [Composer](./06-Analytics/04-composer.md), [Knowledge Catalog](./06-Analytics/06-knowledge-catalog.md), [Cloud Storage](./02-Storage/00-cloud-storage.md), [Choosing a database](./05-Databases/00-choosing-a-database.md), [Security](./01-Security/00-iam.md) |
| Professional Machine Learning Engineer | Professional | Building, deploying and monitoring ML models on Vertex AI | [Vertex AI](./10-AI/00-vertex-ai.md), [BigQuery](./06-Analytics/00-bigquery.md) |

## Notes for the Data Engineer exam

- Expect scenario questions: pick the right storage (BigQuery vs Bigtable vs Spanner vs Cloud SQL), the right processing (Dataflow vs Dataproc vs BigQuery SQL) and the right orchestration (Composer vs Workflows vs Scheduler).
- Security and governance carry real weight: IAM at dataset and column level, policy tags, CMEK, VPC Service Controls, Sensitive Data Protection.
- Know the cost levers: BigQuery partitioning and clustering, editions vs on-demand pricing, Spot VMs for Dataproc workers, storage classes.

:::note
Several data services were renamed in 2026: Cloud Composer is now Managed Service for Apache Airflow, Dataproc is now Managed Service for Apache Spark, and Dataplex is now Knowledge Catalog. Exam material and courses may use either name.
:::
