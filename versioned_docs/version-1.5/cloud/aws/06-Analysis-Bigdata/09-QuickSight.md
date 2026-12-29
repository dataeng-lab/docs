# QuickSight

QuickSight is AWS's serverless BI service: dashboards, reports and ad-hoc analysis in the browser, paid per user rather than per server. It's the usual choice to put charts on top of Athena, Redshift or RDS without running a BI server.

:::note
In October 2025 AWS made QuickSight part of Amazon Quick Suite, where the BI capability is called Quick Sight. The product names have kept shifting since then; the concepts below are unchanged.
:::

## Concepts

- **Data source:** a connection (Redshift, Athena, S3 file, etc.).
- **Dataset:** the data prepared for analysis: selected tables, joins, calculated fields, filters, renamed columns. Light preparation only, not a full ETL tool.
- **Analysis:** where authors build visuals from one or more datasets.
- **Dashboard:** a published, read-only snapshot of an analysis, shared with readers.

## Data sources

- AWS: Redshift, Athena, RDS, Aurora, S3, OpenSearch, Timestream.
- Databases on EC2 or on-premises: MySQL, PostgreSQL, SQL Server, Oracle, and others (through a VPC connection).
- Snowflake, Databricks, Teradata, Presto, Spark.
- SaaS: Salesforce, ServiceNow, Jira, and others.
- Files: CSV, TSV, Excel, JSON, log formats.

## SPICE or direct query

- **SPICE** (Super-fast, Parallel, In-memory Calculation Engine): QuickSight imports the dataset into its own in-memory columnar store. Dashboards are fast and the source database isn't hit by every user. Refresh on a schedule or incrementally.
- **Direct query:** every visual queries the source live. Always fresh, but performance and cost depend on the source (and Athena bills per query).
- SPICE capacity is allocated per account and Region; extra capacity is purchased. Each dataset has its own size limit.

## Security

- Users through IAM Identity Center, SAML/OIDC federation, or QuickSight-managed accounts. Roles: admin, author, reader.
- **Row-level security:** a rules dataset decides which rows each user or group sees.
- **Column-level security:** hide sensitive columns from some users.
- Private VPC connections to reach databases in private subnets.

## Embedding

Dashboards and visuals can be embedded in your own web applications, for registered users or anonymous ones, with row-level security applied.

## Natural language

Amazon Q in QuickSight lets users ask questions in plain English, build visuals and calculations from a prompt, and generate summaries of dashboards.

## Pricing

- Per user per month, at different rates for authors and readers.
- Capacity pricing for readers when you have many occasional or anonymous viewers (e.g. embedded dashboards).
- Extra SPICE capacity is billed per GB.

## When not to use it

- Pixel-perfect or highly custom reporting: QuickSight supports paginated reports, but specialist tools go further.
- Heavy data transformation: do it upstream in Glue, dbt or Redshift, and keep datasets simple.
