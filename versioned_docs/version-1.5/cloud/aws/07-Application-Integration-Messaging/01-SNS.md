# Simple Notification Service (SNS)

SNS is managed pub/sub. A publisher sends a message to a **topic** once, and SNS pushes a copy to every **subscription**. Use it to fan one event out to several consumers, or to send notifications (email, SMS, mobile push).

## Topics and subscriptions

- **Topic**: the named channel publishers write to.
- **Subscription**: an endpoint that receives everything published to the topic, unless a filter says otherwise.
- Supported endpoints:
  - Application-to-application: SQS, Lambda, HTTP/S, Amazon Data Firehose
  - Application-to-person: email, SMS, mobile push
- SNS pushes; subscribers don't poll. If you need buffering, put an SQS queue behind the topic.

## Fan-out (SNS + SQS)

The common pattern: publish to one SNS topic with several SQS queues subscribed.

- Each queue gets its own copy and processes at its own pace.
- Adding a consumer means adding a queue, with no change to the producer.
- The queue policy must allow the topic to send messages.
- S3 event notifications allow one destination per event type and prefix. Sending them to SNS lets several systems react to the same upload.

## Message filtering

A subscription can have a **filter policy**, so it only receives matching messages instead of everything.

- Filter on message attributes (default) or on the JSON message body.
- Example: an `orders` topic where the billing queue only receives `"type": "paid"` events.

```json
{
  "type": ["paid"],
  "amount": [{ "numeric": [">=", 100] }]
}
```

## Standard vs FIFO topics

- **Standard**: high throughput, best-effort ordering, possible duplicates.
- **FIFO**: strict ordering per message group and deduplication, like SQS FIFO. Lower throughput. Typically subscribed by SQS queues. The name must end in `.fifo`.

## Delivery and retries

- SNS retries failed deliveries using a retry policy that depends on the protocol (HTTP/S retries are configurable).
- Attach a **dead-letter queue** (SQS) to a subscription to keep messages that still can't be delivered after retries.
- Delivery status logging to CloudWatch Logs helps debug failed deliveries.

## Security

- Encryption in transit by default; encryption at rest with KMS (optional).
- IAM policies for your principals; **topic policies** for cross-account publishing or for letting services like S3 and CloudWatch alarms publish.

## When not to use it

- You need consumers to replay past messages: SNS doesn't store them. Use Kinesis or MSK.
- You need content-based routing across many AWS and SaaS sources: EventBridge has richer patterns.
