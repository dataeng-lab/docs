# Pub/Sub

- Distributed messaging service
- Serverless
- Global scale message buffer/coupler
- No-ops, global availability and auto-scaling
- Decouples sender and receiver
- Guarantees **at-least-once** delivery
- Exactly-once delivery is only available for the pull method
- Asynchronous messaging (ex: many-to-many) or other combinations
- Messages are stored in **Message Storage**
- Ensures end-to-end encryption (in transit and at rest)
- Kafka Connect can be used to link Pub/Sub to Kafka
- Supports many inputs and outputs

- Patterns
  - One publisher to one subscriber
  - Fan-in or load balancer: multiple pub and multiple sub
  - Fan-out: one pub to multiple sub

## Pull

- Subscriber must send an ack to the subscription.
- Messages are stored up to 7 days.

## Push

The subscriber only responds with 200 OK to the HTTP call, which tells Pub/Sub the message delivery was successful.

![Pub/Sub architecture](../screenshots/pubsub/archi.png)

## Commands

- Pull: `gcloud pubsub subscriptions pull sub-name --auto-ack`

## IAM

## Example

```bash
gcloud pubsub topics create sandiego
gcloud pubsub topics publish sandiego --message "hello"
gcloud pubsub subscriptions create --topic sandiego mySub1
gcloud pubsub subscriptions pull --auto-ack mySub1
gcloud pubsub subscriptions delete mySub1
```
