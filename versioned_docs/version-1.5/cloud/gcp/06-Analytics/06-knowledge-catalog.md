# Knowledge Catalog and Google Cloud Lakehouse

Knowledge Catalog is Google Cloud's data governance service: one catalog to find, describe, profile and check the quality of data across BigQuery, Cloud Storage and databases. Google Cloud Lakehouse (formerly BigLake) lets BigQuery and open-source engines share tables stored in open formats like Apache Iceberg, with the same security. Together they are the governance and lakehouse layer of a GCP data platform.

:::note
Recent renames, according to Google's release notes:
- **Dataplex Universal Catalog is now called Knowledge Catalog** (April 10, 2026). The Dataplex API, `gcloud dataplex` commands and IAM names are unchanged.
- **BigLake is now called Google Cloud Lakehouse** (April 24, 2026). The BigLake metastore is now the Lakehouse runtime catalog. APIs and IAM still use the BigLake name.
- **Data Catalog**, the older metadata service, began a phased shutdown on June 1, 2026. Its metadata moves to Knowledge Catalog; Google publishes a transition guide.
:::

## Knowledge Catalog

- **Catalog and search**: metadata for BigQuery datasets and tables, Cloud Storage, Spanner, Cloud SQL, Bigtable, Pub/Sub, Vertex AI and more is collected automatically. Users search by name, column, description or tag. Custom sources can be added through the API.
- **Business metadata**: attach structured metadata to entries (owners, data domain, sensitivity) and maintain a **business glossary** of terms linked to columns and tables.
- **Data profiling**: scans compute statistics per column (null ratio, distinct values, min, max, top values) and publish them next to the table.
- **Data quality**: rule-based scans (non-null, uniqueness, ranges, regex, SQL expressions) run on a schedule or on demand. Results go to BigQuery and Cloud Logging, so a pipeline can stop when a check fails.
- **Data lineage**: tracks which jobs produced which tables, automatically for BigQuery, Dataproc, Composer and some other services, and through the OpenLineage API for others.
- **Data discovery**: finds structured data files in Cloud Storage and creates BigLake or external tables for them.
- Older Dataplex concepts (lakes, zones and assets for organizing Cloud Storage and BigQuery data by domain) still exist for managing data estates; check the current docs for which features Google recommends for new setups.

## Google Cloud Lakehouse (formerly BigLake)

- **BigLake tables** sit on top of files in Cloud Storage (or S3 and Azure through Omni) and give them BigQuery-level security: row-level and column-level security, and data masking, enforced for BigQuery and for Spark reading through the connectors.
- The table doesn't hand out direct file access to users. A connection's service account reads the files, so users don't need bucket permissions.
- **Apache Iceberg** support: BigQuery can create and manage Iceberg tables in your own bucket (BigQuery tables for Apache Iceberg) with DML, streaming and automatic storage optimization, and read Iceberg tables managed by other engines.
- The **Lakehouse runtime catalog** is a shared metastore, so BigQuery, Spark on Dataproc and other Iceberg engines see the same tables. It also exposes an Iceberg REST catalog interface.
- Metadata caching speeds up queries over large file sets.

The site's [Iceberg section](../../../data/06-apache-iceberg/01-architecture.md) explains how Iceberg tables work.

## Sensitive data

**Sensitive Data Protection** (formerly Cloud DLP) can profile BigQuery and Cloud Storage to find sensitive data like emails, card numbers and national IDs, and send its findings to Knowledge Catalog as tags. See [Security services](../01-Security/02-security-services.md).

## Access control in practice

- Grant access to data with IAM on BigQuery datasets, tables and Lakehouse tables. See [IAM](../01-Security/00-iam.md).
- Use **policy tags** for column-level security on sensitive columns, and row access policies for row filtering.
- Use the catalog to tell people what exists and who owns it; IAM still decides who can read it.

For general governance concepts and tools, see the site's [data governance](../../../data/07-data-governance/01-tools-and-practices.md) page.

## Equivalents

- AWS: Glue Data Catalog and [Lake Formation](../../aws/06-Analysis-Bigdata/10-Lake-Formation.md).
- Azure: [Microsoft Purview](../../azure/06-Analytics/07-purview.md).
