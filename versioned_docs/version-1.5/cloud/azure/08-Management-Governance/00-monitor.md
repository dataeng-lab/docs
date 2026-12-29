# Azure Monitor

Azure Monitor collects metrics and logs from Azure resources, VMs, containers and applications, and lets you query, chart and alert on them. Almost every observability feature in Azure (Application Insights, Container insights, VM insights, Log Analytics) is part of it.

## Two kinds of data

| | Metrics | Logs |
|---|---|---|
| What | Numbers sampled over time (CPU %, requests/s) | Records with many fields (requests, errors, audit events, traces) |
| Where | Azure Monitor metrics database | Log Analytics workspace |
| Query | Metrics explorer | KQL (Kusto Query Language) |
| Latency | Near real time | Usually a few minutes |
| Retention | 93 days | Configurable, from 30 days (default) to years with archive |
| Cost | Platform metrics are free | Billed per GB ingested and retained |

Use metrics for fast alerts and dashboards, logs for investigation and anything that needs correlation.

## Where the data comes from

- **Platform metrics:** collected automatically for every resource.
- **Activity log:** subscription-level record of control-plane operations (who created, changed or deleted what) and service health events. Kept for 90 days; send it to a workspace to keep it longer.
- **Resource logs:** a resource's own logs (Key Vault audit events, Storage reads, SQL queries). Not collected until you create a **diagnostic setting**.
- **Diagnostic settings:** route resource logs and metrics to a Log Analytics workspace, a storage account (cheap archive) or Event Hubs (to stream to another SIEM or tool). Enforce them at scale with Azure Policy.
- **Azure Monitor Agent (AMA):** collects guest OS logs and performance counters from VMs, scale sets and Arc-enabled servers. **Data collection rules (DCRs)** define what to collect and where to send it.
- **Application Insights:** application telemetry (requests, dependencies, exceptions, traces). See below.
- **Container insights / Managed Prometheus:** metrics and logs from AKS clusters.

:::note
The **Log Analytics agent** (MMA/OMS) was retired on August 31, 2024. Use the Azure Monitor Agent with data collection rules.
:::

## Log Analytics and KQL

A Log Analytics workspace stores logs in tables (`AzureActivity`, `AzureDiagnostics`, `Perf`, `AppRequests`, ...). You query them with KQL:

```kusto
// Failed requests per operation over the last hour
AppRequests
| where TimeGenerated > ago(1h) and Success == false
| summarize failures = count() by OperationName
| order by failures desc
```

- Keep the number of workspaces small (often one per environment or region) so you can query across sources.
- Table plans: **Analytics** (full features), **Basic** and **Auxiliary** (much cheaper ingestion, limited queries) for high-volume logs you rarely search.
- Set retention per table; move old data to long-term retention instead of deleting it.

## Application Insights

- Application performance monitoring for web apps and services, in Azure, on-premises or in other clouds.
- Instrument with the **Azure Monitor OpenTelemetry distro** (or auto-instrumentation in App Service, Functions, AKS).
- Shows request rates, response times, failures, dependency calls, a live metrics stream, an application map and distributed traces.
- Availability tests ping your endpoints from several regions.
- Application Insights resources are workspace-based: data is stored in a Log Analytics workspace, so you can join app data with infrastructure logs.

## Alerts

- **Metric alerts:** a metric crosses a threshold, static or dynamic (learned from history).
- **Log search alerts:** a KQL query returns results, evaluated on a schedule.
- **Activity log alerts:** an operation happened (a resource group was deleted) or a service health event affects you.
- **Action groups:** who gets notified and what runs: email, SMS, push, webhooks, Logic Apps, Functions, Automation runbooks, ITSM.
- **Alert processing rules:** suppress notifications during maintenance windows or add action groups across many alert rules.
- Severity runs from 0 (critical) to 4 (verbose).

## Visualizing

- **Workbooks:** interactive reports mixing KQL, metrics and text. Most "insights" pages are workbooks.
- **Dashboards:** pinned tiles in the portal.
- **Azure Managed Grafana:** Grafana with Azure Monitor, Log Analytics and Managed Prometheus as data sources.
- Power BI for business-facing reports on log data.

## Related services

- **Network Watcher:** connection troubleshooting, NSG flow logs and VNet flow logs, packet capture.
- **Service Health:** Azure incidents, planned maintenance and advisories that affect your subscriptions and regions. Set activity log alerts on it.
- **Resource Health:** whether a specific resource (one VM, one database) is available right now, and past platform-caused outages.
- **Azure status page:** public, global view of Azure outages. It shows only widespread issues; Service Health is the one to watch.

## Gotchas

- Resource logs are off by default. If you haven't created diagnostic settings, there's nothing to query when something goes wrong.
- Log ingestion is the main cost driver. Filter at the source (DCR transformations), use cheaper table plans for verbose logs and set a daily cap on non-production workspaces.
- Guest OS memory and disk usage aren't platform metrics; you need the Azure Monitor Agent.
