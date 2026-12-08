# Simple Queue Service (SQS)

SQS is a fully managed message queue. A producer drops messages in, consumers poll them out, and the queue absorbs the difference in speed between the two. Reach for it when you want to decouple services, buffer bursts of work, or retry failed processing without losing messages.

![sqs](./screenshots/sqs.PNG)

## How it works

1. A producer sends a message (`SendMessage`, or `SendMessageBatch` for up to 10).
2. A consumer polls with `ReceiveMessage` and gets up to 10 messages.
3. While the consumer works, the message is hidden from other consumers (the **visibility timeout**).
4. The consumer calls `DeleteMessage` when done. If it doesn't, the message becomes visible again and someone else picks it up.

SQS is pull-based: nothing is pushed to consumers. Throughput scales by adding consumers.

## Limits and settings

| Setting | Value |
|---|---|
| Max message size | 1 MiB (raised from 256 KiB in August 2025) |
| Retention | 1 minute to 14 days, default 4 days |
| Delivery delay | 0 to 15 minutes, per queue or per message |
| Visibility timeout | 0 s to 12 h, default 30 s |
| Long polling wait | up to 20 s |
| Batch size | up to 10 messages per call |

- **Visibility timeout**: set it longer than your worst-case processing time. Too short and messages get processed twice; a consumer that needs more time can call `ChangeMessageVisibility`.
- **Long polling**: set `ReceiveMessageWaitTimeSeconds` above 0 (usually 20). The call waits for messages instead of returning empty, which cuts cost and empty responses. 0 means short polling.
- **Larger payloads**: put the body in S3 and send a pointer. The SQS Extended Client Library does this for you.

:::note
Queues created before August 2025 may still have their maximum message size explicitly set to 256 KiB. Check the queue attribute if you need the larger limit.
:::

## Standard vs FIFO

| | Standard | FIFO |
|---|---|---|
| Delivery | At least once (occasional duplicates) | Exactly-once processing |
| Ordering | Best effort | Strict, per message group |
| Throughput | Nearly unlimited | 300 msg/s per API action, 3,000 with batching; much more in high-throughput mode |
| Name | anything | must end in `.fifo` |

FIFO specifics:

- **Message group ID**: ordering is guaranteed within a group. Different groups are processed in parallel, so pick a group key (customer ID, order ID) that gives you enough parallelism.
- **Deduplication ID**: messages with the same ID within a 5-minute window are dropped. Turn on content-based deduplication to use a SHA-256 of the body instead.

With Standard queues, make consumers idempotent.

## Dead-letter queues

A DLQ is a normal queue that receives messages a consumer keeps failing on.

- Configure a **redrive policy** on the source queue with `maxReceiveCount`: after that many receives without a delete, the message moves to the DLQ.
- The DLQ must be the same type as the source (FIFO for FIFO).
- Set the DLQ's retention longer than the source's. The original enqueue timestamp is kept, so a message can expire sooner than you'd expect.
- Once you've fixed the bug, **redrive** messages from the DLQ back to the source queue (console or API).

## Security

- Encryption at rest is on by default for new queues with SSE-SQS (SQS-managed keys). Switch to SSE-KMS when you need your own key and CloudTrail records of key use.
- Encryption in transit: HTTPS endpoints. Enforce it with `aws:SecureTransport` in the queue policy.
- Access: IAM policies for your own principals, **queue policies** (resource-based) for cross-account access or for letting SNS, S3 or EventBridge send messages.

## SQS with Lambda

Lambda polls the queue for you through an **event source mapping** and invokes your function with batches.

- Set the queue's visibility timeout to at least 6 times the function timeout.
- Return partial batch failures (`ReportBatchItemFailures`) so one bad message doesn't make the whole batch retry.
- Use maximum concurrency on the event source mapping to avoid overwhelming a downstream database.

## SQS, SNS, EventBridge or Kinesis?

| Need | Use |
|---|---|
| Buffer work for one consumer group, retries, backpressure | SQS |
| Push one message to many subscribers (fan-out) | SNS |
| Route events by content to many targets, SaaS events, schedules | EventBridge |
| Ordered stream that several consumers read and can replay | Kinesis Data Streams or MSK |

## Gotchas

- Deleting is the consumer's job. Forgetting to delete means endless reprocessing.
- `PurgeQueue` deletes everything, and you can only call it once every 60 seconds.
- Standard queues can deliver a message twice, even with a correct visibility timeout.
