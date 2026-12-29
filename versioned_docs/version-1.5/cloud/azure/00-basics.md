# Azure basics

This page covers how Azure is laid out: where resources physically run, how they are organized and billed, and who is responsible for what. For general cloud ideas (benefits, IaaS/PaaS/SaaS, public/private/hybrid), see [Cloud concepts](../Concepts.md).

## Global infrastructure

- **Geography:** a market such as the United States, Europe or Japan, made of one or more regions. Data residency and compliance rules are usually defined at this level.
- **Region:** a set of datacenters in one metro area, connected by a low-latency network. Azure has 60+ regions. You pick a region for almost every resource. Not every service or VM size exists in every region, so check before you design.
- **Availability zone (AZ):** a physically separate group of one or more datacenters inside a region, with its own power, cooling and network. Regions that support zones have three.
  - **Zonal** resources are pinned to one zone (a VM in zone 2).
  - **Zone-redundant** resources are spread across zones by Azure (ZRS storage, zone-redundant SQL Database).
  - Fault domains and update domains are a different, older idea: they belong to availability sets inside a single datacenter. See [Virtual machines](./03-Compute/00-virtual-machines.md).
- **Region pairs:** many older regions are paired with another region in the same geography (e.g. North Europe and West Europe). Azure staggers platform updates across a pair and some services (GRS storage, for example) replicate to the paired region. Many newer regions have no pair; for those you choose the secondary region yourself.
- **Sovereign clouds:** separate instances of Azure with their own portals and endpoints: Azure Government (US public sector) and Azure operated by 21Vianet (China).
- **Edge:** Azure Front Door and the CDN serve content from points of presence close to users.

Services roll out in tiers: foundational services are in every region, others arrive based on demand. Check "Products available by region" before you commit to a region.

## Shared responsibility

| | On-premises | IaaS (VMs) | PaaS (App Service, SQL Database) | SaaS (Microsoft 365) |
|---|---|---|---|---|
| Data, devices, accounts and identities | You | You | You | You |
| Application | You | You | You | Microsoft |
| OS, runtime, middleware | You | You | Microsoft | Microsoft |
| Physical hosts, network, datacenter | You | Microsoft | Microsoft | Microsoft |

Whatever the model, you always own your data, who has access to it and the devices used to reach it.

## Resource hierarchy

![Azure hierarchy: a management group contains subscriptions, a subscription contains resource groups, and a resource group contains resources](./img/hierarchy.excalidraw.svg)

From the top:

- **Microsoft Entra tenant:** the identity directory for an organization. Every subscription trusts exactly one tenant. See [Microsoft Entra ID](./01-Identity-Security/00-entra-id.md).
- **Management groups:** folders for subscriptions. They can be nested up to six levels below the root management group. Policies and role assignments set here apply to everything below.
- **Subscriptions:** the billing unit and a boundary for access, quotas and policy. Common pattern: separate subscriptions for production, non-production and shared services.
- **Resource groups:** containers for resources that share a lifecycle (deployed, updated and deleted together).
  - A resource belongs to exactly one resource group. Resource groups can't be nested.
  - A resource group has a location, but only for its metadata. Its resources can live in other regions.
  - Deleting a resource group deletes everything in it.
  - Most resources can be moved between resource groups and subscriptions.
- **Resources:** a VM, a storage account, a database. Each has a resource ID such as `/subscriptions/<id>/resourceGroups/<rg>/providers/Microsoft.Storage/storageAccounts/<name>`.

Access ([RBAC](./01-Identity-Security/01-rbac.md)), [Azure Policy and locks](./08-Management-Governance/01-governance.md) are inherited down this tree.

## Azure Resource Manager

Every management request (portal, Azure CLI, PowerShell, SDKs, REST, ARM/Bicep templates, Terraform) goes through **Azure Resource Manager (ARM)**. ARM authenticates the caller with Entra ID, checks RBAC and Policy, then forwards the request to the resource provider (`Microsoft.Compute`, `Microsoft.Storage`, ...). That is why all tools give the same result and why one set of permissions covers all of them. See [ARM templates and Bicep](./09-Deployment/00-arm-bicep.md) and [Tools](./09-Deployment/01-tools.md).

## Pricing

- **Pay-as-you-go:** billed per second, minute or hour depending on the service. No commitment.
- **Reservations:** commit to a specific resource (VM size, SQL vCores, Cosmos DB throughput) for one or three years for a large discount.
- **Savings plans for compute:** commit to an hourly spend on compute for one or three years. Less discount than reservations, but it applies across VM sizes and regions.
- **Azure Hybrid Benefit:** reuse existing Windows Server and SQL Server licenses with Software Assurance to pay only for the base compute.
- **Spot VMs:** unused capacity at a deep discount; Azure can evict them with 30 seconds' notice.
- **Free account:** a credit for the first 30 days, plus some services free for 12 months and some always free within limits.
- Data transfer into Azure is free. Data leaving a region (to the internet or to another region) is charged.

Estimating cost:

- **Pricing calculator:** estimate the monthly cost of the services you plan to run.
- **TCO calculator:** compare the cost of running a workload on-premises with running it in Azure.

## Cost Management

- **Cost analysis:** break spend down by subscription, resource group, service, location or tag.
- **Budgets:** set an amount for a scope (management group, subscription, resource group) and get alerts at thresholds such as 80 % and 100 %. A budget alerts; it does not stop resources. To act automatically, trigger an action group.
- **Alerts:** budget alerts, credit alerts and department spending quota alerts (Enterprise Agreements).
- **Advisor cost recommendations:** idle and oversized resources, reservation suggestions. See [Governance](./08-Management-Governance/01-governance.md).
- **Exports:** scheduled cost exports to a storage account for your own reporting.

### Tags

Tags are name/value pairs on resources, resource groups and subscriptions, such as `env=prod` or `costCenter=1234`.

- Used for cost allocation, automation and ownership.
- Up to 50 tags per resource. Names and values are limited in length, and some resource types don't support tags.
- Tags are **not inherited** from the resource group. Use an Azure Policy (`Inherit a tag from the resource group`) to copy them down.

## SLAs

- Each service publishes an SLA, e.g. 99.9 % or 99.99 % monthly uptime, often depending on configuration (a single VM with premium disks vs VMs across availability zones).
- The SLA gives service credits, not a guarantee that nothing fails.
- **Composite SLA:** when components depend on each other, multiply their SLAs. A web app at 99.95 % calling a database at 99.99 % gives about 99.94 % for the whole. Redundancy (two regions, zones) is how you get above a single component's SLA.

## Support plans

- **Basic:** included with every subscription. Billing and subscription support, documentation, Service Health, Advisor.
- **Developer:** business-hours technical support for trial and non-production use.
- **Standard:** 24/7 technical support for production workloads.
- **Professional Direct:** faster response plus proactive guidance. Microsoft has been steering customers toward Unified support, so check whether it is still sold.
- **Unified (Enterprise):** organization-wide contract covering Azure and other Microsoft products, with a technical account manager.

## Cloud vs on-premises

- On-premises means buying hardware up front (CapEx), running and patching it, and planning capacity for peak load. You keep full control.
- In the cloud you pay for use as an operating expense (OpEx), scale in minutes and hand the physical layer to the provider.
- What you give up: some control and customization, predictable long-term cost for steady workloads (it can end up more expensive than owned hardware), and you depend on the provider's roadmap, outages and support.
- Hybrid setups are common: Azure Arc manages on-premises and other-cloud servers and Kubernetes clusters from Azure. See [Governance](./08-Management-Governance/01-governance.md).
