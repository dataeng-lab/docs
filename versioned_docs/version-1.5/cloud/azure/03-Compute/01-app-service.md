# App Service

App Service is a PaaS for hosting web apps, REST APIs and mobile back ends over HTTP. You bring code or a container, and Azure runs the servers, OS patching, load balancing and scaling. It's the default choice for a typical web app that doesn't need Kubernetes.

## App Service plans

The **plan** is the compute you pay for: a region, a pricing tier and a number of instances. Every app runs in a plan, and several apps can share one plan (and its CPU and memory).

| Tier | Use |
|---|---|
| Free / Shared | Trying things out. Shared infrastructure, no SLA, no custom scaling |
| Basic | Dedicated VMs for small production or dev/test. Manual scale, no slots |
| Standard | Production: autoscale, deployment slots, daily backups |
| Premium v3 | Faster hardware, more instances and slots, zone redundancy |
| Isolated v2 | Runs in an App Service Environment v3: a single-tenant deployment inside your own VNet, for strict isolation or very large scale |

- Billing is per instance in the plan, whether or not apps are busy. Deleting an app doesn't stop the charge; deleting or scaling down the plan does.
- Paid tiers (Basic and up) have a 99.95% SLA.

## Code or container

- Runs on Windows or Linux.
- Built-in stacks: .NET, Java, Node.js, Python, PHP.
- Or run your own container image from Azure Container Registry, Docker Hub or another registry.

## Deployment

- GitHub Actions, Azure DevOps pipelines, zip deploy, local Git, FTP (avoid), or pull a container image.
- **Deployment slots** (Standard and up): a staging copy of the app with its own URL. Deploy to staging, warm it up, then **swap** with production. Swapping again rolls back.
- Slot settings can be marked "sticky" so a connection string stays with its slot during a swap.

## Scaling

- **Scale up:** move the plan to a bigger tier or size.
- **Scale out:** add instances, manually or with autoscale rules (CPU, memory, HTTP queue length, schedule). Premium v3 also offers automatic scaling based on HTTP traffic.
- Turn on **Always On** so the app isn't unloaded after idle time (otherwise the first request is slow).

## Networking

- **VNet integration** (outbound): lets the app call resources in your VNet, such as a database with a private endpoint.
- **Private endpoint** (inbound): gives the app a private IP so it's only reachable from your network.
- **Access restrictions:** allow or deny inbound traffic by IP, service tag or VNet.
- These are separate features; most private setups need both.

## Security and configuration

- **Built-in authentication** ("Easy Auth"): sign-in with Entra ID, Microsoft accounts, Google, GitHub and others without writing auth code.
- **Managed identity** to call other Azure services. See [Entra ID](../01-Identity-Security/00-entra-id.md).
- **Key Vault references** in app settings, e.g. `@Microsoft.KeyVault(SecretUri=...)`, so secrets stay in [Key Vault](../01-Identity-Security/02-key-vault.md).
- **Custom domains** with free App Service managed certificates, or your own certificate.
- HTTPS only and a minimum TLS version can be enforced.

## WebJobs

Background scripts or programs that run in the same plan as the web app, triggered, scheduled or continuous. For new event-driven background work, [Functions](./02-functions.md) is usually a better fit.

## Static Web Apps

A separate service for static front ends (React, Angular, Vue, Hugo...). It builds from GitHub or Azure DevOps, serves files from a global network, gives every pull request a preview environment, and can add an API backed by Functions. Use it when the app is mostly static; use App Service when you need a server-side app.

## When not to use it

- Long-running or non-HTTP background processing: use Functions, Container Apps jobs or Batch.
- Many microservices that need service discovery, sidecars or custom networking: use Container Apps or AKS.
- Full OS control or software that needs installing on the host: use VMs.
