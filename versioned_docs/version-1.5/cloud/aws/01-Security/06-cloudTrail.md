# CloudTrail

CloudTrail records API calls made in your account, whether they come from the console, CLI, SDKs or AWS services themselves. It answers "who did what, when, from where". It's the first place to look when a resource changes or disappears.

## Event history (free, on by default)

- The last **90 days** of **management events** in the Region, viewable and searchable in the console.
- It covers read and write management calls (e.g. `RunInstances`, `DeleteBucket`, `DescribeInstances`). Data events are not included.
- You can't change the retention or export it directly. For anything beyond 90 days, create a trail.

## Event types

| Type | Examples | Logged by default |
|---|---|---|
| Management events | Create, modify or delete resources, IAM changes, console sign-ins | Yes |
| Data events | S3 `GetObject`/`PutObject`, Lambda `Invoke`, DynamoDB item operations | No. High volume, extra cost; enable them per resource with advanced event selectors |
| Insights events | Unusual spikes in API call rate or error rate | No. Paid; detects anomalies against a baseline |
| Network activity events | API calls going through VPC endpoints | No |

## Trails

- A trail delivers events to an **S3 bucket**, and optionally to **CloudWatch Logs** (for metric filters and alarms) and EventBridge.
- Make it **multi-Region**, so activity in Regions you don't use is still captured.
- An **organization trail**, created in the management or delegated admin account, logs every account in AWS Organizations. Member accounts can't turn it off.
- Delivery is usually within about 5 minutes of the call. It is not real time.
- Log files are encrypted with SSE-S3 by default. Use SSE-KMS for tighter control over who can read them.
- **Log file integrity validation** writes signed digest files, so you can prove logs weren't changed or deleted.

## CloudTrail Lake

A managed event data store that you query with SQL. It keeps events for years and can ingest events from outside AWS. Use it instead of running Athena over the S3 bucket when you want a managed option.

## Best practices

- One multi-Region organization trail, delivered to a bucket in a separate log archive account.
- On that bucket: block public access, versioning, Object Lock or MFA delete, and a tight bucket policy.
- Turn on log file integrity validation and SSE-KMS.
- Send to CloudWatch Logs and alarm on sensitive events: root sign-in, IAM policy changes, `StopLogging`, security group changes.
- Turn on data events only where you need them (e.g. buckets holding sensitive data), to control cost.
- Use AWS Config and Security Hub to check that CloudTrail stays enabled.
