# Azure Functions

Azure Functions runs small pieces of code in response to events: an HTTP request, a timer, a new blob, a queue message. You write the function and Azure handles the servers and scaling. Use it for event-driven glue, lightweight APIs, scheduled jobs and small data-processing steps.

## Triggers and bindings

- A **trigger** starts the function. Each function has exactly one.
- **Bindings** connect the function to data without SDK boilerplate. Input bindings read data in; output bindings write results out.

| Trigger | Typical use |
|---|---|
| HTTP | APIs and webhooks |
| Timer | Scheduled jobs (CRON expression) |
| Blob / Event Grid | React to new files in Storage. The Event Grid-based blob trigger is faster and more reliable than polling |
| Queue Storage | Simple background work |
| Service Bus | Reliable business messaging |
| Event Hubs | Streaming telemetry, processed in batches per partition |
| Cosmos DB | React to document changes (change feed) |

Example: a function triggered by a Service Bus message reads a customer record with a Cosmos DB input binding and writes a file with a Blob output binding.

## Hosting plans

| Plan | Scaling | Cold starts | VNet | Notes |
|---|---|---|---|---|
| **Flex Consumption** | Event-driven, scales to zero, fast scale-out | Yes, but you can keep instances "always ready" | Yes | Recommended serverless plan. Pay per execution and memory |
| **Consumption** | Scales to zero | Yes | No | The original serverless plan. Short timeouts |
| **Premium (Elastic Premium)** | Event-driven, with pre-warmed instances | No | Yes | Always-on minimum instances, so a monthly cost even when idle |
| **Dedicated** | Manual or autoscale | No (with Always On) | Yes | Runs in an [App Service](./01-app-service.md) plan you already pay for |
| **Container Apps** | KEDA-based, scales to zero | Yes | Yes | Functions packaged as containers next to other Container Apps |

- On the classic Consumption plan a function times out after 5 minutes by default (10 maximum). Other plans allow much longer runs.
- An HTTP-triggered function must respond within about 230 seconds whatever the plan, because of the load balancer in front. For longer work, return early and continue asynchronously (Durable Functions or a queue).

## Cold starts

When no instance is running, the first request waits for the host to start and load your code. To reduce it: Flex Consumption always-ready instances, the Premium plan, smaller packages, fewer dependencies, and creating clients once outside the function body.

## Durable Functions

Functions are stateless by default. **Durable Functions** adds stateful workflows written as code, with the state saved for you between steps.

- **Orchestrator functions** define the workflow. They must be deterministic, because they are replayed from history.
- **Activity functions** do the actual work (call an API, write a file).
- **Entity functions** hold small pieces of state (for example a counter) that you read and update by name.

Common patterns:

- **Function chaining:** run steps in order, passing output to the next step.
- **Fan-out/fan-in:** start many activities in parallel, then aggregate the results.
- **Async HTTP APIs:** start a long job and give the caller a status URL to poll.
- **Human interaction:** wait for an approval event, with a timeout.

## Languages

C#, JavaScript/TypeScript, Python, Java and PowerShell, plus any language through custom handlers. For .NET, use the **isolated worker model**; the older in-process model is being retired.

## Security

- Function keys protect HTTP endpoints but are shared secrets. Prefer Entra ID authentication (built-in auth) or put API Management in front.
- Use a managed identity and identity-based connections for Storage, Service Bus and Event Hubs instead of connection strings.

## When not to use it

- Long, CPU-heavy jobs: use Container Apps jobs, Batch, or Databricks/Data Factory for data work.
- Complex workflows with many connectors and little code: [Logic Apps](../07-Integration/01-logic-apps.md) may be simpler.
- Steady high traffic: an App Service plan or containers can be cheaper than per-execution billing.
