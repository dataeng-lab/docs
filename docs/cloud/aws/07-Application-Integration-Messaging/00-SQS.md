# Simple Queue Service (SQS)

- Oldest offering (over 10 years old)
- Fully managed, serverless
- Scales from 1 to 10,000s of messages per second
- No limit on messages in the queue
- Low latency (`< 10 ms` on publish and receive)
- Scales horizontally with more consumers
- Delivery delay: 0 to 15 minutes
- Max **_256 KB_** per message
- Encrypted in transit by default, **_not_** at rest
- Retention: **_1 minute to 14 days_**, default 4 days
- **Long polling**
  - When the queue is empty, a consumer can **wait** for messages to arrive
  - Set by the queue attribute **ReceiveMessageWaitTimeSeconds**: 0 (default) means short polling, above 0 means long polling

## Dead Letter Queues

## Standard and FIFO

- **Standard**
  - At-least-once delivery: occasional duplicates
  - Best-effort ordering: messages may occasionally arrive out of order
- **FIFO**
  - Each message processed exactly once, in the exact order sent
  - Only 300 messages per second
