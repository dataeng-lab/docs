# Pub/Sub

Pub/Sub is Google Cloud's serverless messaging service. Publishers send messages to a **topic**, and each **subscription** on that topic gets its own copy to deliver to its subscribers. It decouples producers from consumers, absorbs bursts, and is the usual entry point for streaming data into Dataflow or BigQuery. There are no partitions or brokers to manage; it scales on its own and is global.

![Pub/Sub message flow: a publisher sends a message to a topic, the topic stores it and passes it to a subscription, subscribers receive it and send an ack back to the subscription](./img/pubsub-flow.png)

## Concepts

- **Topic**: named resource that publishers send messages to.
- **Subscription**: a named stream of messages from one topic. Each subscription receives every message published after it was created. Several subscribers can share one subscription to split the load.
- **Message**: data (up to **10 MB**) plus optional attributes (key-value pairs) and an optional ordering key.
- **Ack**: the subscriber confirms it processed a message. Unacked messages are redelivered after the **ack deadline** (10 seconds by default, up to 10 minutes, extendable by client libraries while processing).

Patterns:

- **One-to-one**: one topic, one subscription, one subscriber.
- **Fan-out**: one topic, several subscriptions. Each subscription (for example "billing", "analytics", "audit") gets every message.
- **Fan-in / load balancing**: many publishers to one topic, and many subscribers sharing one subscription.

## Delivery

| | Pull | Push | Export subscriptions |
|---|---|---|---|
| How it works | Subscriber calls Pub/Sub to fetch messages (StreamingPull keeps a connection open) | Pub/Sub sends each message as an HTTPS POST to your endpoint | Pub/Sub writes messages directly to BigQuery or Cloud Storage |
| Ack | Explicit ack call | HTTP 2xx response (102, 200, 201, 202 or 204) | Automatic |
| Use it when | High throughput, Dataflow, workers you control | Serverless endpoints like Cloud Run | No-code landing of raw events |

- Delivery is **at-least-once** by default: a message can arrive more than once, so make consumers idempotent.
- **Exactly-once delivery** is available on **pull** subscriptions within one region: once a message is acked successfully, it isn't redelivered. Dataflow handles deduplication for you either way.
- **Ordering keys**: messages with the same ordering key, published in the same region, are delivered in order. Ordering is per key, not global, and lowers throughput for that key.

## Retention and replay

- Unacked messages are kept in a subscription for up to **7 days** (default 7 days).
- Acked messages can also be retained on the subscription, and a **topic** can retain messages for up to **31 days**.
- **Seek** rewinds a subscription to a timestamp or to a **snapshot**, so you can reprocess messages after a bug fix.
- A subscription with no activity expires after 31 days by default; set expiration to "never" for long-lived subscriptions.

## Failure handling

- **Retry policy**: immediate redelivery or exponential backoff between attempts.
- **Dead-letter topic**: after a set number of delivery attempts (5 to 100), the message is forwarded to another topic for inspection instead of being retried forever.
- **Filtering**: a subscription can filter on message attributes, so subscribers only receive what they need (filtered-out messages are acked automatically and not billed as delivered).

## Schemas

- Attach an **Avro** or **Protocol Buffers** schema to a topic. Pub/Sub rejects messages that don't match.
- Schemas have revisions, so producers and consumers can evolve together.

## Security

- IAM roles on topics and subscriptions: `roles/pubsub.publisher`, `roles/pubsub.subscriber`, `roles/pubsub.viewer`, `roles/pubsub.editor`, `roles/pubsub.admin`. See [IAM](../01-Security/00-iam.md).
- Encrypted in transit and at rest; CMEK is supported. Message storage can be restricted to chosen regions with a **message storage policy**.
- Push endpoints can verify an OIDC token signed for a service account, so only Pub/Sub can call them.

## Commands

```bash
gcloud pubsub topics create sandiego
gcloud pubsub subscriptions create mySub1 --topic=sandiego --ack-deadline=30
gcloud pubsub topics publish sandiego --message="hello" --attribute=source=lab
gcloud pubsub subscriptions pull mySub1 --auto-ack --limit=10
gcloud pubsub subscriptions delete mySub1
```

## Pub/Sub or Kafka

| | Pub/Sub | Google Cloud Managed Service for Apache Kafka | Self-managed Kafka |
|---|---|---|---|
| Model | Topics and subscriptions, per-message acks | Kafka topics, partitions and consumer offsets | Same |
| Operations | None: no partitions or capacity to plan | Google runs the brokers; you size the cluster | You run everything |
| Ordering | Per ordering key | Per partition | Per partition |
| Retention | Up to 7 days on subscriptions, 31 days on topics | Configurable, long retention possible | Configurable |
| Ecosystem | Google Cloud integrations, BigQuery and Cloud Storage subscriptions | Kafka clients, Kafka Connect, existing tooling | Same |
| Choose it when | New GCP-native streaming | Existing Kafka apps or a need for the Kafka API | Full control, other clouds or on-prem |

See the site's [Kafka concepts](../../../data/05-apache-kafka/01-concepts.md) for how Kafka works.

:::note
Pub/Sub Lite, a cheaper zonal variant with provisioned capacity, is deprecated. Use Pub/Sub or Managed Service for Apache Kafka for new work.
:::

## When not to use it

- You need a durable, replayable log kept for weeks or months with consumers tracking their own offsets: use Kafka.
- Simple task queues with rate limiting and scheduled delivery to HTTP handlers: Cloud Tasks fits better. See [Integration](../07-integration.md).
- Large payloads: store the object in Cloud Storage and publish a reference to it.
