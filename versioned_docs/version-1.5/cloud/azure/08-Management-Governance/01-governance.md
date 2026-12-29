# Governance

Governance in Azure means keeping many subscriptions consistent and compliant without reviewing every deployment by hand. The main tools are management groups to organize subscriptions, Azure Policy to enforce rules, locks to prevent accidents, tags for ownership and cost, and Advisor for recommendations.

## Management groups

- Group subscriptions into a tree under the **tenant root group**, e.g. Platform, Landing Zones/Production, Landing Zones/Non-production, Sandbox.
- Up to six levels below the root.
- Policy assignments and RBAC role assignments on a management group apply to every subscription below it.
- A subscription has exactly one parent management group.

## Azure Policy

Azure Policy evaluates resources against rules, both when they are created or updated and on a regular compliance scan.

- **Policy definition:** one rule in JSON, e.g. "allowed locations", "storage accounts must disable public network access".
- **Initiative:** a group of definitions assigned together, e.g. the Microsoft cloud security benchmark or ISO 27001.
- **Assignment:** applies a definition or initiative to a scope (management group, subscription, resource group), with parameters and optional exclusions. Inherited by child scopes.
- **Exemptions:** exclude a specific resource or scope, with a reason and an expiry date.

Effects:

| Effect | What it does |
|---|---|
| **Deny** | Blocks the create or update request |
| **Audit** | Allows it, marks the resource non-compliant |
| **Append** | Adds fields to the request (e.g. a firewall rule) |
| **Modify** | Adds, changes or removes tags and some properties |
| **DeployIfNotExists** | Deploys a related resource when it's missing (e.g. a diagnostic setting) |
| **AuditIfNotExists** | Flags a resource when a related resource is missing |
| **Disabled** | Turns the policy off without unassigning it |

- **Remediation tasks** apply `Modify` and `DeployIfNotExists` to resources that already existed before the assignment. These effects need a managed identity on the assignment.
- Start new policies in Audit, check the compliance report, then switch to Deny.

Typical policies: allowed regions, allowed VM sizes, required tags, no public IPs on NICs, diagnostic settings everywhere, TLS 1.2 minimum, private endpoints for PaaS services.

## Resource locks

Locks protect resources from accidental changes, even by Owners.

- **CanNotDelete:** users can read and modify the resource but not delete it.
- **ReadOnly:** users can read but not modify or delete it.
- Apply at subscription, resource group or resource level. Child resources inherit the lock.
- Locks apply to the control plane only. A ReadOnly lock on a storage account doesn't stop writing blobs, but it does block operations that are POST requests to ARM, such as listing the account keys. It also blocks scaling, restarts and similar actions. Use ReadOnly sparingly.
- To create or delete locks you need `Microsoft.Authorization/locks/*`: Owner, User Access Administrator, or a custom role with that permission.
- Deleting a resource group fails if any resource in it has a delete lock.

## Tags

- Name/value metadata for ownership, environment, cost center and automation. Limits are covered in [Azure basics](../00-basics.md).
- Not inherited automatically. Use policies such as "Require a tag on resource groups" and "Inherit a tag from the resource group if missing".
- Cost Management can group and filter by tag.

## Blueprints (retired)

:::note
**Azure Blueprints** is being retired. New blueprint definitions can't be created from July 31, 2026; Microsoft fully retires the service on January 31, 2027. Replace blueprints with **deployment stacks** (with deny settings) and **template specs**, plus Azure Policy. See [ARM templates and Bicep](../09-Deployment/00-arm-bicep.md).
:::

Blueprints packaged role assignments, policy assignments, ARM templates and resource groups into one versioned definition you could assign to subscriptions.

## Azure Advisor

Free recommendations across five categories:

- **Cost:** idle or oversized VMs, unused disks and IPs, reservation and savings plan suggestions.
- **Security:** pulled from Defender for Cloud.
- **Reliability:** single points of failure, missing backups, no zone redundancy.
- **Operational excellence:** deprecated features, best-practice configuration.
- **Performance:** throttling, undersized resources.

Advisor gives a score per category. Recommendations can be exported or alerted on.

## Azure Resource Graph

Query the inventory of every resource you can see, across subscriptions, in seconds, with KQL:

```kusto
resources
| where type =~ 'microsoft.storage/storageaccounts'
| where properties.allowBlobPublicAccess == true
| project name, resourceGroup, subscriptionId, location
```

Use it in the portal (Resource Graph Explorer), the CLI (`az graph query`) or workbooks. It's also what powers most portal list views.

## Azure Arc

Arc extends Azure management to resources outside Azure:

- **Servers:** Windows and Linux machines on-premises or in other clouds get a resource ID, so Policy, RBAC, Defender for Cloud, Update Manager and the Azure Monitor Agent work on them.
- **Kubernetes:** any conformant cluster, with GitOps (Flux) configuration and Azure Policy.
- **SQL Server:** inventory, licensing (including pay-as-you-go), Defender and best-practice assessment for SQL Server running anywhere.
- **Data services and VMware/SCVMM** environments.

## Landing zones

The **Cloud Adoption Framework** describes how to set up Azure at scale. Its **Azure landing zone** reference is a management group hierarchy, a set of policies, a hub network or Virtual WAN, central logging and identity, and subscription vending for application teams. It's available as Bicep and Terraform modules. Use it as the starting point for any organization with more than a few subscriptions.

## Compliance resources

- **Service Trust Portal:** Microsoft's audit reports (SOC, ISO, PCI), compliance guides and data protection documents.
- **Microsoft Purview Compliance Manager:** tracks your own compliance controls across Microsoft services.
