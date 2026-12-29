# Messaging and events

Azure has four messaging services, and the main question is whether you are sending a **message** (a request that a receiver must process, like "create this order") or an **event** (a notice that something happened, like "a file was uploaded"). Pick the simplest one that fits.

| | Queue Storage | Service Bus | Event Grid | Event Hubs |
|---|---|---|---|---|
| Kind | Messages | Messages (enterprise) | Discrete events | Event stream |
| Delivery | Consumers poll | Consumers pull (or push via SDK) | Push to handlers (or pull with namespaces) | Consumers read partitions |
| Ordering | No | FIFO with sessions | No | Per partition |
| Max size | 64 KB | 256 KB Standard, up to 100 MB Premium | 1 MB per event | 1 MB per event (Standard and up) |
| Retention | Until processed or TTL | Until processed or TTL | Retried up to 24 hours | Time-based (days); replayable |
| Protocols | HTTPS | AMQP, HTTPS, JMS 2.0 (Premium) | HTTPS, MQTT (namespaces) | AMQP, Kafka, HTTPS |
| Typical use | Simple background jobs | Orders, payments, workflows between services | Reacting to Azure resource changes, webhooks | Telemetry, logs, clickstreams at high volume |

## Queue Storage

- Part of a [storage account](../02-Storage/00-storage-account.md). Very cheap and simple.
- Messages up to **64 KB**; queues can hold millions of messages (up to the account's capacity).
- Default time-to-live is **7 days**, configurable, including never expiring.
- **At-least-once** delivery: a consumer gets a message, which becomes invisible for a **visibility timeout**, then deletes it when done. If the consumer crashes, the message reappears and another consumer picks it up, so make processing idempotent.
- No ordering, no dead-letter queue (track the dequeue count yourself), no pub/sub.

## Service Bus

A fully managed message broker for business-critical messaging.

- **Queues:** point-to-point, one consumer gets each message.
- **Topics and subscriptions:** publish once, and each subscription gets a copy. **Filters** (SQL-like or correlation) decide which messages a subscription receives.
- **Peek-lock** receive: the message is locked while processed, then completed, abandoned or dead-lettered. Receive-and-delete is also available.
- **Sessions:** group related messages by session ID for ordered (FIFO) processing per session.
- **Dead-letter queue:** messages that exceed the max delivery count, expire, or fail filters go there for inspection.
- **Duplicate detection** within a time window, using the message ID.
- **Scheduled messages** and deferral.
- **Transactions** across operations on the same namespace.
- **Tiers:**
  - **Basic:** queues only.
  - **Standard:** topics, sessions, transactions; shared capacity; 256 KB messages.
  - **Premium:** dedicated capacity (messaging units), messages up to 100 MB, JMS 2.0, VNet and private endpoints, geo-replication.
- Authenticate with Entra ID and RBAC roles (`Azure Service Bus Data Sender` / `Data Receiver`) instead of connection strings.

## Event Grid

An event routing service: sources publish events, and Event Grid pushes them to subscribers.

- **System topics:** events from Azure services, e.g. blob created in Storage, resource changes in a subscription, a new image in Container Registry.
- **Custom topics:** your applications publish their own events.
- **Event subscriptions** route events to handlers: Functions, Logic Apps, Service Bus, Event Hubs, Storage queues, webhooks.
- **Filtering** by event type, subject prefix or suffix, and advanced filters on event data.
- Retries with exponential backoff for up to 24 hours by default, then **dead-lettering** to a storage container.
- Supports the **CloudEvents** schema as well as the Event Grid schema.
- **Event Grid namespaces** add an **MQTT broker** (for IoT devices) and **pull delivery**, where consumers fetch events instead of exposing an endpoint.
- Pay per operation; the first 100,000 operations each month are free.

## Event Hubs

A big-data streaming platform: millions of events per second into partitions that consumers read at their own pace, with replay. It also speaks the Kafka protocol. It's covered with the analytics services: see [Event Hubs](../06-Analytics/06-event-hubs.md).

## How to choose

- A task for one worker, simple and cheap: **Queue Storage**.
- Business transactions that need ordering, dead-lettering, duplicate detection or pub/sub with filters: **Service Bus**.
- "Tell me when something happens" and trigger code: **Event Grid**.
- High-volume telemetry for analytics or stream processing: **Event Hubs**.
- They combine: Event Grid can drop blob events into a Service Bus queue for reliable processing; Event Hubs can feed Stream Analytics.
