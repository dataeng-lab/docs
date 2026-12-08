# Observability: Cloud Monitoring and Logging

Google Cloud Observability (formerly Stackdriver) is the set of managed services for metrics, logs, traces and errors. Every Google Cloud service sends data to it without setup; VMs and your own apps need an agent or a library.

:::note
Stackdriver was renamed in 2020. You will still see the old name in older courses and some tooling; the services are now Cloud Monitoring, Cloud Logging, Cloud Trace, Cloud Profiler and Error Reporting.
:::

## Cloud Monitoring

- **Metrics:** built-in metrics for every service (CPU of a VM, BigQuery slot usage, Pub/Sub backlog, Dataflow system lag), plus custom metrics and log-based metrics.
- **Metrics scopes:** one project can view metrics from many projects, so you can monitor a whole environment from a central project.
- **Dashboards:** predefined per service, or custom (also manageable as JSON in Terraform).
- **Alerting policies:** a condition on a metric (threshold, absence, forecast) or on logs, with notification channels (email, Slack, PagerDuty, Pub/Sub, webhooks) and documentation for the on-call person.
- **Uptime checks:** probe an HTTP, HTTPS or TCP endpoint from several locations around the world.
- **SLOs:** define service level objectives on availability or latency and alert on error budget burn rate.
- **Ops Agent:** install on Compute Engine VMs to collect memory, disk and process metrics and application logs, which aren't visible from outside the VM.
- **Managed Service for Prometheus:** a managed backend for Prometheus metrics (on GKE or elsewhere), queried with PromQL.

## Cloud Logging

- **Log Router:** every log entry passes through it. **Sinks** send matching entries to a destination:
  - log buckets in Cloud Logging
  - BigQuery datasets (for SQL analysis)
  - Cloud Storage (cheap archive)
  - Pub/Sub (to stream to a SIEM or a third-party tool)
  - another project or an aggregated sink at folder or organization level
- **Exclusions** drop noisy logs before storage to save cost.
- **Default buckets:**
  - `_Required`: Admin Activity and System Event audit logs, kept 400 days, free, can't be changed.
  - `_Default`: everything else, kept 30 days by default. Retention can be extended (billed).
- **Log Analytics:** upgrade a log bucket to query logs with SQL, and link it to BigQuery.
- **Log-based metrics:** count or extract values from logs and use them in alerts.

Example query in the Logs Explorer (errors from one Cloud Run service in the last hour):

```text
resource.type="cloud_run_revision"
resource.labels.service_name="orders-api"
severity>=ERROR
```

## Cloud Audit Logs

| Type | What it records | Enabled |
|---|---|---|
| Admin Activity | Changes to configuration or metadata (create VM, change IAM) | Always, free |
| Data Access | Reads of configuration and reads or writes of user data | Off by default, except for BigQuery; enable per service (can be high volume) |
| System Event | Actions by Google systems (live migration of a VM) | Always, free |
| Policy Denied | Requests blocked by a security policy (VPC Service Controls) | On, can be excluded |

Send audit logs to a locked-down project through an organization-level sink so they survive project deletion.

## Other tools

- **Cloud Trace:** distributed tracing for latency analysis; receives OpenTelemetry data.
- **Cloud Profiler:** continuous low-overhead CPU and memory profiling of production code.
- **Error Reporting:** groups exceptions from logs and notifies on new errors.
