# Managed Prometheus and Grafana

These two services run the usual open-source monitoring stack for you. They're most useful when you already use Prometheus and Grafana, typically with Kubernetes, and don't want to operate them.

## Amazon Managed Service for Prometheus (AMP)

- Serverless, Prometheus-compatible storage and query for metrics. You don't run Prometheus servers or manage their storage.
- Ingest metrics with Prometheus **remote write** from your own Prometheus, the ADOT collector, or the agentless **managed collector** for EKS.
- Query with **PromQL**; define recording and alerting rules, and route alerts with the managed Alertmanager (for example, to SNS).
- Data is replicated across three AZs in the Region. You pay for samples ingested, storage and queries.

## Amazon Managed Grafana (AMG)

- Managed Grafana workspaces: AWS handles servers, upgrades and scaling.
- Users sign in through IAM Identity Center or a SAML identity provider.
- Built-in data sources include CloudWatch, AMP, X-Ray, OpenSearch, Athena, Redshift and Timestream, plus common third-party ones.
- Use it to build dashboards that combine metrics from several accounts and services.

## Prometheus/Grafana or CloudWatch?

- Already running Prometheus exporters and Grafana dashboards, or heavy on Kubernetes: AMP and AMG.
- Mostly AWS-managed services with built-in metrics: CloudWatch is simpler.
