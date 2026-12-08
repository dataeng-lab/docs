# CloudWatch

CloudWatch is the default place for monitoring on AWS: metrics, logs, alarms and dashboards. Most services send metrics to it automatically, and it's where you go first when something looks wrong.

## Metrics

- A metric is a time series identified by a **namespace** (`AWS/EC2`, `AWS/Lambda`, or your own), a name and **dimensions** (`InstanceId=i-123`).
- **Built-in metrics** are free and arrive automatically. The more managed the service, the more you get.
- EC2 sends metrics every 5 minutes by default; **detailed monitoring** (paid) gives 1-minute data.
- **Custom metrics**: publish your own with `PutMetricData`, or extract them from logs with the Embedded Metric Format. Standard resolution is 1 minute; **high resolution** goes down to 1 second.
- Metrics are retained for 15 months, with data rolled up to coarser periods as it ages.

### What EC2 doesn't send

The hypervisor can see CPU, network and disk I/O, but not what happens inside the OS. Memory usage, disk space and application logs need the **CloudWatch agent** on the instance (installed and configured through Systems Manager, for example).

## Alarms

An alarm watches one metric (or a metric math expression) and changes state when a threshold is crossed.

- **States**: `OK`, `ALARM`, `INSUFFICIENT_DATA`.
- **Evaluation**: *period* (length of each data point), *evaluation periods* (how many recent points to look at) and *datapoints to alarm* (how many of them must breach). For example, "3 out of 5 one-minute periods above 80 % CPU".
- **Missing data**: choose whether missing points count as breaching, not breaching, ignored or missing.
- **Actions**: notify an SNS topic, scale an Auto Scaling group, stop/terminate/reboot/recover an EC2 instance, or create a Systems Manager OpsItem.
- **Anomaly detection**: the alarm uses a band learned from the metric's history instead of a fixed threshold.
- **Composite alarms**: combine alarms with AND/OR logic to cut noise (page only when both latency and error rate are high).

## Logs

- **Log group**: a set of streams that share retention and access settings, usually one per application or Lambda function.
- **Log stream**: events from one source (one instance, one container).
- **Log event**: a timestamp and a message.
- Retention defaults to **never expire**. Set it on every log group, or the bill grows forever.
- Encrypted at rest by default; you can use your own KMS key.

Ways to use logs:

- **Logs Insights**: query language for searching and aggregating logs.

  ```sql
  fields @timestamp, @message
  | filter @message like /ERROR/
  | stats count(*) by bin(5m)
  ```

- **Metric filters**: turn matching log lines into a metric (count of `ERROR`), then alarm on it.
- **Subscription filters**: stream logs in near real time to Lambda, Kinesis Data Streams, Amazon Data Firehose or OpenSearch.
- **Export to S3**: batch export for archiving (not real time).
- **Live Tail**: watch logs arrive as they're written, for debugging.

## Other features

- **Dashboards**: graphs and numbers from several accounts and Regions on one page.
- **Synthetics canaries**: scripts that check an endpoint or a user flow on a schedule.
- **Application Signals and X-Ray**: request tracing and service maps to find where latency comes from.
- **Container Insights**: metrics and logs for ECS and EKS clusters.
- **Contributor Insights**: top-N analysis on logs (which IPs or keys cause the most errors).
- **Cross-account observability**: a monitoring account can see metrics, logs and traces from source accounts.

## Gotchas

- Custom metrics, detailed monitoring, log ingestion and Logs Insights queries all cost money; logs are usually the biggest item.
- Alarms on metrics that only report when something happens (errors) need careful missing-data settings.
