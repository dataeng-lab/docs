# OpenSearch

Amazon OpenSearch Service runs OpenSearch, the open-source fork of Elasticsearch and Kibana. Use it for full-text search, log and observability analytics, and vector search. It used to be called Amazon Elasticsearch Service (the "ELK" stack on AWS), and it can still run older Elasticsearch versions up to 7.10.

## Building blocks

- **OpenSearch:** the search and analytics engine. Data is stored as JSON documents in indexes, split into shards spread across data nodes.
- **OpenSearch Dashboards:** the visualization UI (the fork of Kibana).
- **Ingestion:** OpenSearch Ingestion (a managed version of Data Prepper, the counterpart of Logstash), Firehose, Lambda, or clients like Fluent Bit and Logstash.

## Deployment options

| | Managed clusters (domains) | OpenSearch Serverless |
|---|---|---|
| You manage | Instance types, node count, shards, storage tiers | Nothing; capacity in OCUs scales automatically |
| Unit | Domain | Collection: search, time series or vector search |
| Fits | Steady workloads, full control over plugins and settings | Variable workloads, less operations |

Managed clusters are not serverless: you pick sizes, and resizing happens via a blue/green deployment in the background with no downtime, but it isn't automatic.

## Managed clusters in practice

- **Dedicated master nodes** (three) keep the cluster stable; use them in production.
- **Multi-AZ with standby:** three AZs, one held as standby, for 99.99% availability.
- **Storage tiers:** hot (EBS or instance storage), **UltraWarm** (S3-backed, read-only, cheaper) and **cold** (detached, attach when needed). Index State Management moves indexes between tiers by age.
- Size shards at roughly 10–50 GB. Too many small shards waste memory; too few large ones slow recovery.

## Ingestion patterns

- Logs: CloudWatch Logs subscription or Fluent Bit, to OpenSearch Ingestion or Firehose, to OpenSearch.
- Streams: Kinesis Data Streams or MSK, to OpenSearch Ingestion or Firehose.
- Zero-ETL from DynamoDB (keep a searchable copy of a table) and direct queries on S3 data without loading it.
- S3 files: OpenSearch Ingestion reading S3, or a Lambda function triggered by S3 events.

## Security

- Run domains inside a VPC, or use public endpoints with an access policy.
- **Fine-grained access control:** roles with index-, document- and field-level permissions.
- Dashboards login through **Amazon Cognito**, SAML (e.g. IAM Identity Center or Okta), or the internal user database.
- Encryption at rest with KMS, node-to-node encryption, HTTPS enforced.

## Vector search

OpenSearch supports k-NN vector fields. It is a common choice for the retrieval step of RAG applications, and Bedrock Knowledge Bases can use OpenSearch Serverless as their vector store.

## When not to use it

- As the primary database: it's a search index. Keep the source of truth elsewhere (DynamoDB, RDS, S3).
- Ad-hoc SQL analytics over large historical data: Athena or Redshift are cheaper.
- Heavy transactional updates on the same documents.
