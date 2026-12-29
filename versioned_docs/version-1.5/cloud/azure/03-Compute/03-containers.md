# Containers

Azure has several ways to run containers. Container Instances runs one container group with nothing to manage, Container Apps adds autoscaling and revisions on top of hidden Kubernetes, and AKS gives you a real Kubernetes cluster. All of them pull images from a registry, usually Azure Container Registry.

## Choosing

| | Container Instances | Container Apps | AKS | App Service (containers) |
|---|---|---|---|---|
| Model | Single container group | Serverless apps and jobs | Managed Kubernetes | Web app platform |
| Scale to zero | Stops when the process ends | Yes | No (node pools keep at least one node, except with special setups) | No |
| Autoscaling | None | KEDA rules (HTTP, queues, events) | HPA, KEDA, cluster autoscaler | Autoscale rules |
| Kubernetes API access | No | No | Yes | No |
| Ops effort | Lowest | Low | Highest | Low |
| Good for | Short jobs, bursts, simple tasks | Microservices, APIs, event-driven workers | Large platforms, full control, Kubernetes tooling | A single web app or API in a container |

## Azure Container Registry (ACR)

- Private registry for container images and OCI artifacts (Helm charts).
- Tiers: Basic, Standard, Premium. Premium adds **geo-replication**, private endpoints and higher throughput.
- **ACR Tasks** build images in Azure (on commit or when a base image updates).
- Pull with a **managed identity** (`AcrPull` role) rather than admin credentials.
- Microsoft Defender for Containers can scan images for vulnerabilities.

## Azure Container Instances (ACI)

- Runs a **container group** (one or more containers sharing network and storage) without any servers or orchestrator.
- Billed per second for the vCPU and memory you request.
- Can run in a VNet, mount Azure Files, and use a managed identity.
- No autoscaling, rolling updates or service discovery. Restart policy: Always, OnFailure or Never.
- Good for build agents, one-off scripts and batch jobs. AKS can burst pods onto ACI with **virtual nodes**.

## Azure Container Apps

- Serverless containers. Kubernetes runs underneath, but you never see or upgrade the cluster.
- **Scaling** with KEDA: HTTP traffic, CPU/memory, or events such as Service Bus or Event Hubs backlogs. Scales to zero.
- **Revisions:** each deployment creates an immutable revision. Split traffic between revisions for blue/green or canary releases.
- **Jobs:** run containers on demand, on a schedule or per event, until they finish.
- **Dapr** integration for service invocation, pub/sub and state.
- **Environments** group apps that share a VNet and logs. **Workload profiles** choose between consumption (pay per use) and dedicated hardware, including GPUs.
- Built-in ingress with HTTPS, custom domains and authentication.

## Azure Kubernetes Service (AKS)

- Azure runs the Kubernetes **control plane**; you run the worker nodes (VMs in your subscription).
- **Pricing tiers:** Free (control plane at no cost, no financially backed SLA) and Standard (uptime SLA, for production). You pay for the nodes in both.
- **Node pools:** a *system* pool runs core cluster pods; *user* pools run your workloads. Pools can use different VM sizes, Windows nodes, GPUs or **Spot VMs**.
- **Scaling:** the cluster autoscaler adds and removes nodes; the Horizontal Pod Autoscaler or KEDA scales pods.
- **Networking:** Azure CNI Overlay is the usual choice (pods get IPs from a private range, so they don't consume VNet addresses). kubenet is legacy and being retired.
- **Identity:** Entra ID integration for `kubectl` access with Kubernetes RBAC or Azure RBAC, and **workload identity** so pods use a managed identity to reach Azure services without secrets.
- **AKS Automatic:** a mode where Azure chooses and manages node pools, scaling, networking and upgrades for you, with production defaults.
- **Upgrades:** Kubernetes versions are supported for about a year. Use auto-upgrade channels and planned maintenance windows, and upgrade node pools regularly.
- Ingress options include the application routing add-on (managed NGINX) and Application Gateway for Containers. See [Load balancing](../04-Network/01-load-balancing.md).

## Gotchas

- AKS is still Kubernetes: you own the cluster version, node OS images, add-ons and the workloads' security. Pick Container Apps unless you need the Kubernetes API.
- Plan VNet address space before creating AKS with flat Azure CNI, where every pod gets a VNet IP.
- ACI has no autoscaling. If you find yourself scripting restarts and scale-out, move to Container Apps.
