# Logic Apps

Logic Apps builds automated workflows from a visual designer and hundreds of prebuilt **connectors** (Office 365, Salesforce, SAP, SQL, Service Bus, HTTP...). Use it to integrate systems and automate business processes with little code, for example "when an email with an invoice arrives, save the attachment to Blob Storage, extract the data and post a message to Teams".

## How a workflow is built

- **Trigger:** what starts the workflow: a schedule, an HTTP request, a new message in Service Bus, a new row in SQL, a new email.
- **Actions:** the steps that follow: call a connector, transform data, run a condition, loop over items, call a Function or another workflow.
- Control flow: conditions, switch, for-each loops (parallel by default), until loops, scopes with error handling (run after "has failed").
- Each run keeps a **run history** with the inputs and outputs of every step, which makes debugging easy.
- Workflows are stored as JSON (Workflow Definition Language), so they can go into source control and be deployed with templates.

## Consumption vs Standard

| | Consumption | Standard |
|---|---|---|
| Hosting | Multi-tenant, shared | Single-tenant, on the Azure Functions runtime |
| Billing | Per action and connector call | Per hosting plan (vCPU and memory), plus some connector costs |
| Workflows per resource | One | Many |
| Networking | Public (outbound IPs can be allow-listed) | VNet integration and private endpoints |
| Stateless workflows | No | Yes (faster, no run history persisted) |
| Local development | Portal or VS Code | VS Code, runs locally |
| Best for | Occasional, low-volume automation | Production integration, high volume, private networking |

## Connectors

- **Built-in** connectors run inside the Logic Apps runtime (HTTP, Service Bus, Event Hubs, SQL in Standard...) and are generally faster and cheaper.
- **Managed** connectors run in Microsoft's shared infrastructure and cover SaaS products (Microsoft 365, Salesforce, ServiceNow...).
- **Custom connectors** wrap your own REST APIs.
- Use managed identities for connections where the connector supports them.

## Enterprise integration

An **integration account** (or the built-in features of Standard) adds B2B capabilities: trading partners, agreements, schemas and maps, and EDI protocols such as AS2, X12 and EDIFACT. This is the route for replacing BizTalk Server.

## Logic Apps vs related services

| Service | Choose it when |
|---|---|
| **Logic Apps** | Integrating many systems with connectors; IT-owned workflows |
| **Azure Functions** | The logic is mostly code, or performance and fine control matter. See [Functions](../03-Compute/02-functions.md) |
| **Power Automate** | Business users automate their own tasks in Microsoft 365. Same designer, managed in the Power Platform |
| **Data Factory** | Moving and transforming large data volumes. See [Data Factory](../06-Analytics/00-data-factory.md) |

## Gotchas

- In Consumption, every action costs money, and loops over large lists multiply that quickly. Estimate cost before running workflows at volume.
- Connectors have throttling limits. Check them for high-volume workflows.
- Large payloads and long-running loops are slow. Hand heavy processing to Functions or Data Factory.
