# Looker and Looker Studio

Google has two BI products with similar names. **Looker** is an enterprise BI platform built around a governed semantic model written in LookML. **Looker Studio** (formerly Data Studio) is a free, self-service dashboard tool. Use Looker when many teams need consistent metrics; use Looker Studio for quick reports and dashboards, especially on BigQuery.

## Looker

- **LookML** is a modeling language that defines tables, joins, dimensions and measures once, in Git. Every report then uses the same definition of "revenue" or "active user".
- Users explore data through **Explores** built on the model, without writing SQL. Looker generates SQL and runs it in the database (BigQuery, Snowflake, Redshift, PostgreSQL and many others); it doesn't copy the data.
- Dashboards, scheduled reports and alerts, embedded analytics for your own apps, and an API.
- **Looker (Google Cloud core)** is the version provisioned and billed through Google Cloud, with IAM integration and private networking. The original Looker is also offered as a separately licensed service.
- Developers need to learn LookML, and licenses are priced per user. It pays off when a shared semantic layer matters more than speed of setup.

## Looker Studio

- Free, browser-based reports and dashboards. Connect to BigQuery, Google Sheets, Cloud SQL, Google Analytics and hundreds of partner connectors.
- It's part of Google's Workspace-style tools rather than a Cloud console service; reports are shared like Google Docs.
- **Looker Studio Pro** adds team workspaces, project-level asset ownership (reports don't disappear when an employee leaves) and support, for a per-user fee.
- It can also connect to Looker models, so self-service reports use Looker's governed metrics.

:::note
Data Studio was renamed Looker Studio in October 2022. Google has reportedly been bringing back the Data Studio name for the free edition in 2026, so you may see either name.
:::

### Credentials

Each data source uses either:

- **Owner's credentials**: viewers see data through the report owner's access. Easy to share, but anyone with access to the report sees the data.
- **Viewer's credentials**: each viewer must have access to the underlying data (for example BigQuery IAM). Safer for sensitive data.

### Freshness and caching

- Looker Studio caches query results to keep reports fast and to limit queries against the source.
- Set **data freshness** per data source (for example every 15 minutes, every hour, every 12 hours). Owners and editors can force a refresh from the report.
- On BigQuery, each refresh runs a query that is billed to the project of the credentials used. Pick the freshness you actually need, and use partitioned tables or aggregate tables to keep queries small.

## Speeding up dashboards on BigQuery

- **BI Engine** keeps frequently used BigQuery data in memory and speeds up queries from Looker Studio, Looker and Connected Sheets. You reserve memory per project and location.
- Build summary tables or materialized views for dashboards instead of querying raw event tables directly. See [BigQuery](./00-bigquery.md).

## Which one?

| Need | Use |
|---|---|
| Governed metrics shared across many teams, embedded analytics | Looker |
| Quick dashboards and reports, small teams, free | Looker Studio |
| Business users who live in spreadsheets | Connected Sheets (Google Sheets on top of BigQuery) |

AWS equivalent: [QuickSight](../../aws/06-Analysis-Bigdata/09-QuickSight.md). Azure equivalent: Power BI, part of [Microsoft Fabric](../../azure/06-Analytics/03-microsoft-fabric.md).
