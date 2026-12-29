# Data integration

Google Cloud has several services for getting data in: bulk file transfers, scheduled imports into BigQuery, change data capture from databases, and visual pipeline builders. This page covers each one and when to pick it.

## Which tool?

| Need | Use |
|---|---|
| Copy files from S3, Azure, HTTP or on-prem storage into Cloud Storage, once or on a schedule | Storage Transfer Service |
| Move hundreds of terabytes when the network is too slow | Transfer Appliance |
| Scheduled imports into BigQuery from SaaS apps, S3, Redshift or Teradata | BigQuery Data Transfer Service |
| Replicate database changes (CDC) into BigQuery or Cloud Storage continuously | Datastream |
| Build ETL pipelines visually with many connectors | Cloud Data Fusion |
| Clean and shape files interactively, without code | Dataprep |
| Migrate a whole database to Cloud SQL or AlloyDB | Database Migration Service |
| Custom streaming or batch logic | [Dataflow](./02-dataflow.md) |

## Storage Transfer Service

- Managed transfers into Cloud Storage from Amazon S3, Azure Blob Storage, HTTP/HTTPS URLs, other Cloud Storage buckets, and on-premises file systems (with agents you install).
- Scheduled or one-off jobs; transfers only new or changed files; can delete source files after transfer.
- Filters by prefix and modification time, bandwidth limits for on-prem agents, and event-driven transfers triggered by S3 or Cloud Storage notifications.
- For a few files, `gcloud storage cp` or `rsync` is enough. Storage Transfer Service is for large, recurring or cross-cloud copies.

## Transfer Appliance

- A storage device Google ships to your datacenter. You copy data onto it, ship it back, and Google uploads it into a Cloud Storage bucket.
- Worth it when sending the data over your link would take weeks (for example hundreds of terabytes over a 1 Gbps line). Data is encrypted on the device.
- Availability depends on the country; check the product page.

## BigQuery Data Transfer Service

- Scheduled, managed imports into BigQuery.
- Sources include Google products (Google Ads, YouTube, Google Analytics 4, Campaign Manager), Cloud Storage, Amazon S3, Azure Blob Storage, Amazon Redshift and Teradata migrations, plus third-party connectors.
- Also runs **scheduled queries** inside BigQuery.
- No pipeline code to maintain; you pay for the transfers of some connectors and for BigQuery storage and queries. See [BigQuery](./00-bigquery.md).

## Datastream

- Serverless **change data capture** (CDC): reads the transaction logs of MySQL, PostgreSQL, Oracle and SQL Server (and some other sources) and streams inserts, updates and deletes.
- Destinations: **BigQuery** directly (tables kept up to date with upserts) or **Cloud Storage** (Avro or JSON files), often followed by a Dataflow template to process them.
- Does an initial backfill of existing data, then continuous replication with low latency.
- Connects through IP allowlists, an SSH tunnel, or private connectivity (VPC peering).
- The source database needs CDC prerequisites enabled: binary logging for MySQL, logical replication for PostgreSQL, LogMiner or Binary Reader for Oracle.

## Cloud Data Fusion

- Fully managed, visual ETL/ELT built on the open-source **CDAP** project. You drag and drop sources, transforms and sinks, and Data Fusion runs the pipeline on ephemeral **Dataproc** clusters (Spark).
- Hundreds of connectors and transforms (databases, SaaS apps, files, BigQuery, Cloud Storage), plus a wrangler for interactive data preparation.
- Lineage at dataset and field level, pipeline versioning, and a plugin model for custom code.
- **Editions**: Developer (low cost, for testing), Basic and Enterprise (high availability, more concurrent pipelines and features). Each instance bills per hour while it exists, on top of the Dataproc cost of each run.
- Suits teams that prefer visual pipelines over code, or that are moving from tools like Informatica or Talend. For code-first teams, Dataflow or Dataproc is usually more flexible.

## Dataprep

- **Dataprep by Trifacta** is a visual tool for exploring, cleaning and transforming data. It suggests transformations as you click on the data.
- It's a partner product, operated by Alteryx (which acquired Trifacta), and is enabled from the Google Cloud console. Data stays in your project; jobs run on **Dataflow** or push down to **BigQuery**.
- Inputs: CSV, JSON, Avro, Parquet and others from Cloud Storage or BigQuery tables. Outputs: CSV, JSON, Avro or BigQuery tables, compressed or not.
- IAM: `roles/dataprep.user` lets people run Dataprep in a project. The Dataprep service account needs access to Cloud Storage, BigQuery and Dataflow in the project.
- Because a third party runs it, check its pricing, terms and data handling before adopting it.

## Database Migration Service

Lift-and-shift migrations of MySQL, PostgreSQL, SQL Server and Oracle databases into Cloud SQL or AlloyDB, with continuous replication until cutover. It moves databases rather than feeding an analytics pipeline; for analytics, use Datastream.

## ETL or ELT

- **ELT** (load raw data into BigQuery, transform with SQL) is the common default on Google Cloud: loading is cheap, BigQuery scales the transformations, and the raw data stays available for reprocessing.
- **ETL** (transform before loading, with Dataflow or Dataproc) makes sense when data must be cleaned, masked or reduced before it lands, or when the transformation doesn't fit SQL.
