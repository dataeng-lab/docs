# AWS Lambda

Lambda runs your code in response to events without any servers to manage. You upload a function, AWS runs as many copies as the incoming events need, and you pay per request and per millisecond of run time. Use it for event-driven glue, APIs with uneven traffic and small data processing steps.

## How it is invoked

| Invocation | Sources | Errors and retries |
|---|---|---|
| Synchronous | API Gateway, ALB, function URLs, SDK `Invoke` | The caller gets the error and decides whether to retry |
| Asynchronous | S3, SNS, EventBridge, CloudWatch Logs | Lambda queues the event and retries twice. Failed events go to a **destination** (SQS, SNS, Lambda, EventBridge) or a DLQ |
| Event source mapping (polling) | SQS, Kinesis, DynamoDB Streams, MSK and self-managed Kafka, Amazon MQ | Lambda polls and sends batches to your function. On failure the batch is retried. For streams, this blocks the shard until the batch succeeds or expires, so configure bisect on error, max retries and an on-failure destination |

## Limits worth knowing

- Timeout: up to **15 minutes**.
- Memory: **128 MB to 10,240 MB**. CPU is allocated in proportion to memory (about 1 vCPU at 1,769 MB, up to 6 vCPUs).
- `/tmp` storage: 512 MB by default, configurable up to 10 GB.
- Payload: **6 MB** for synchronous requests and responses. 1 MB for asynchronous events.
- Package: **50 MB** zipped for direct upload, **250 MB** unzipped including layers, or a **10 GB** container image.
- Environment variables: 4 KB in total.

## Concurrency

- Concurrency is the number of requests running at the same moment. The default quota is **1,000 per Region per account**, shared by all your functions. It is a soft limit.
- **Reserved concurrency**: guarantees a function a share of the pool and also caps it. Setting it to 0 stops the function from running.
- **Provisioned concurrency**: keeps a number of execution environments initialized, so those requests have no cold start. You pay for the warm capacity.
- Requests over the limit are throttled: synchronous callers get a 429, and asynchronous events are retried.

## Cold starts

- The first request to a new execution environment downloads the code and runs the initialization code (everything outside the handler). That is the cold start, from about 100 ms to a few seconds.
- Environments are reused for later requests, so create SDK clients and database connections outside the handler.
- To reduce cold starts: smaller packages, fewer dependencies, provisioned concurrency, or **SnapStart** (Java, Python, .NET), which restores a snapshot of an initialized environment.

## Permissions

- **Execution role**: an IAM role that defines what the function can call (S3, DynamoDB, CloudWatch Logs, ...).
- **Resource-based policy**: defines who can invoke the function (for example lets S3 or another account call it). The console adds it when you configure a trigger.

## Networking

- By default a function runs in an AWS-owned network with internet access, but it can't reach resources in your VPC.
- Attached to a VPC, it uses **Hyperplane ENIs** in your subnets to reach private resources such as RDS. It then loses internet access. To reach the internet or AWS services, add a **NAT gateway** or VPC endpoints.
- To call RDS from many concurrent functions, put **RDS Proxy** in front of the database so the functions share connections instead of opening one each.

## Packaging and deployment

- **Layers**: shared libraries or runtimes packaged separately and attached to functions (up to 5).
- **Versions** are immutable snapshots of code and configuration. **Aliases** (`prod`, `staging`) point to a version and can split traffic between two versions for canary releases.
- Runtimes: Node.js, Python, Java, .NET, Ruby, or any language through a custom runtime or a container image.
- **Lambda@Edge** and **CloudFront Functions** run code at CloudFront edge locations. See [CloudFront](../04-Network/04-cloud-front.md).

## Pricing

- Number of requests, plus duration multiplied by memory (GB-seconds), billed per millisecond.
- ARM (Graviton) functions cost less per GB-second.
- Provisioned concurrency, extra `/tmp` storage and data transfer are billed separately.

## When not to use it

- Jobs longer than 15 minutes: use Fargate, Batch, Glue or Step Functions to split the work.
- Steady, high, predictable load: containers or EC2 are often cheaper.
- Large stateful processing (big joins, Spark-style shuffles): use Glue or EMR.
- Latency-critical paths that can't tolerate cold starts, unless you pay for provisioned concurrency.
