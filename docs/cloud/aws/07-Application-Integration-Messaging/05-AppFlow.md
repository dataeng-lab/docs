# Amazon AppFlow

AppFlow moves data between SaaS applications and AWS without writing integration code. You define a **flow** (source, destination, trigger, mappings) and AppFlow runs it.

## Sources and destinations

- SaaS sources: Salesforce, SAP (via OData), ServiceNow, Zendesk, Slack, Google Analytics, Marketo, and many more.
- AWS destinations: S3, Redshift, Snowflake, EventBridge, and back to some SaaS apps (for example, S3 to Salesforce).
- Custom connectors can be built with the Custom Connector SDK.

## Triggers

- **On demand**: run when you start it.
- **Scheduled**: every N minutes, hours or days, with full or incremental transfers.
- **Event**: run when the SaaS app emits a change event (supported for some sources, such as Salesforce).

## Transformations

- Field mapping and merging, masking and truncation.
- Filtering records by field values.
- Validation rules (drop the record or stop the flow on bad data).
- Output formats in S3: JSON, CSV or Parquet, with partitioning by date.

## Security

- Data is encrypted in transit and at rest (AWS-managed or your KMS key).
- Some sources support AWS PrivateLink, so traffic doesn't cross the public internet.
- SaaS credentials are stored as connection profiles, backed by Secrets Manager.

## When not to use it

- Very high-volume or low-latency replication from databases: use DMS or Kinesis.
- Complex transformations: land the raw data in S3 with AppFlow, then transform with Glue or SQL.
