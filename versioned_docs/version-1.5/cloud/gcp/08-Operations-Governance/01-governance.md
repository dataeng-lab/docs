# Governance and cost management

How to keep many projects consistent, compliant and affordable: organization policies, a sensible folder layout, tags and labels, quotas, and billing controls.

## Organization Policy Service

IAM says who can do something; organization policies say what can be done at all, whoever asks.

- A policy applies a **constraint** to an organization, folder or project and is inherited downward. A child can override it if the parent allows.
- Common constraints:
  - `gcp.resourceLocations`: only allow resources in approved regions (data residency).
  - `iam.disableServiceAccountKeyCreation`: no downloadable service account keys.
  - `compute.vmExternalIpAccess`: no external IPs on VMs.
  - `compute.requireOsLogin`: SSH access managed through IAM.
  - `iam.allowedPolicyMemberDomains` (domain restricted sharing): only grant roles to identities from your domains.
  - `storage.publicAccessPrevention`: no public buckets.
- **Custom constraints** let you write your own rules on resource fields for supported services.
- Test with **dry-run** policies before enforcing.

## Folder and project design

- One project per application **and** environment (`sales-api-dev`, `sales-api-prod`) keeps IAM, quotas and billing separate.
- Folders by environment or business unit, with policies and IAM set at folder level.
- Shared projects for networking (Shared VPC host), logging and security tooling.
- Google's **landing zone** guidance and the Cloud Foundation setup in the console create this baseline: organization, folders, groups, billing, logging and network.

## Labels and tags

| | Labels | Tags |
|---|---|---|
| What | Key-value metadata on a resource | Key-value resources defined at org or project level and bound to resources |
| Inherited | No | Yes, down the hierarchy |
| Used for | Cost breakdown in billing reports, filtering, automation | IAM Conditions, organization policies, firewall policies |
| Who can set them | Anyone who can edit the resource | Controlled by IAM on the tag itself |

Use labels like `team`, `env` and `cost-center` consistently so the billing export can be grouped by them.

## Quotas and limits

- **Quotas** cap how much of a resource a project can use (vCPUs per region, API requests per minute). Many can be raised from the Quotas page; some limits can't.
- Check quotas before large launches: a Dataflow job or GKE scale-up can fail on CPU or IP address quotas.
- Quota alerts can be set in Cloud Monitoring.

## Billing and cost control

- **Budgets and alerts:** at billing account or project level, on actual or forecasted spend. Budgets don't stop resources; for a hard stop, send budget notifications to Pub/Sub and have a function disable billing or scale down.
- **Billing export to BigQuery:** standard (daily cost per service and SKU) and detailed (per resource) usage data. Build dashboards on it in Looker Studio.
- **Recommender / Active Assist:** suggestions to delete idle VMs and disks, right-size machines, buy commitments, and remove unused IAM grants.
- **Committed use discounts** and Spot VMs are covered in [Basics](../00-basics.md).

## Other controls

- **Liens:** a lien on a project blocks its deletion until the lien is removed, useful for production and shared projects.
- **Cloud Asset Inventory:** search and export all resources and IAM policies across the organization, with history and change feeds.
- **Essential Contacts:** choose who receives security, billing and technical notifications from Google.
