# EventBridge

EventBridge is a serverless event router. AWS services, SaaS partners and your own apps send events to an **event bus**; **rules** match events by content and send them to **targets**. It also covers scheduling and point-to-point integrations (Pipes). It used to be called CloudWatch Events, and it still uses the same default bus.

## Event buses

| Bus | Receives |
|---|---|
| Default | Events from AWS services in your account (EC2 state changes, S3 via EventBridge notifications, CodePipeline, ...) |
| Custom | Events your own applications send with `PutEvents` |
| Partner | Events from SaaS integrations (Datadog, Zendesk, Shopify, ...) |

- A **resource-based policy** on a bus lets other accounts send to it. This is how you centralize events from many accounts.
- A rule can target a bus in another account or Region.

## Rules and event patterns

A rule has an event pattern and up to five targets. The pattern matches on any field of the event JSON.

```json
{
  "source": ["aws.ec2"],
  "detail-type": ["EC2 Instance State-change Notification"],
  "detail": { "state": ["stopped", "terminated"] }
}
```

- Patterns support prefix, suffix, numeric ranges, `anything-but` and `exists` matching.
- **Targets**: Lambda, SQS, SNS, Step Functions, Kinesis, Firehose, ECS tasks, another event bus, API destinations, and more.
- **Input transformer**: reshape the event before it reaches the target.
- **API destinations**: call any HTTP endpoint as a target, with auth and rate limiting handled by EventBridge.
- Failed deliveries are retried (up to 24 hours by default) and can go to an SQS dead-letter queue.

## Archive and replay

- Archive events from a bus, all of them or those matching a pattern, for a set retention.
- Replay an archive back onto the bus to reprocess after a bug fix or to test a new consumer.

## Schema registry

- Discovers the structure of events on a bus and stores it as a schema, with versions.
- Generates code bindings (Java, Python, TypeScript, Go) so you work with typed objects instead of raw JSON.

## EventBridge Scheduler

- Creates one-time or recurring schedules (cron, rate, or a specific time) with time zone support.
- Invokes thousands of AWS API actions directly, not only the rule targets.
- Handles millions of schedules, with retries and a DLQ.
- Prefer it over scheduled rules on the event bus for new work.

## EventBridge Pipes

Point-to-point integration between one source and one target, without glue code:

`source → filter → enrich (optional) → target`

- Sources: SQS, Kinesis, DynamoDB Streams, MSK or self-managed Kafka, Amazon MQ.
- Enrichment: Lambda, Step Functions Express, API Gateway, API destination.
- Example: DynamoDB Stream → keep only `INSERT` events → Step Functions.

## When to pick EventBridge over SNS

- Many event types going to different targets based on content: EventBridge.
- SaaS events, cross-account routing, archive and replay: EventBridge.
- Very high throughput fan-out with minimal latency, or SMS, email and mobile push: SNS.
