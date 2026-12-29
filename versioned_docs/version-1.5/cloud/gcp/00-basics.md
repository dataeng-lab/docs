# Google Cloud basics

How Google Cloud is laid out, how resources are organized, and how you pay for them. Generic cloud ideas (IaaS/PaaS/SaaS, elasticity, public vs hybrid) are in [Cloud concepts](../Concepts.md).

## Global infrastructure

- **Region:** an independent geographic area, such as `europe-west1` (Belgium) or `us-central1` (Iowa). Most regions have three zones.
- **Zone:** a deployment area inside a region, such as `europe-west1-b`. Treat a zone as a single failure domain.
- **Multi-region:** a large area (`US`, `EU`, `ASIA`) used by some storage and analytics services, such as Cloud Storage buckets and BigQuery datasets.
- **Edge points of presence:** locations on Google's network where Cloud CDN caches content and where traffic enters Google's backbone.

![Google Cloud locations: regions are made of zones](./screenshots/archi/locations.png)

Resources have a scope, and the scope decides what a failure takes down:

| Scope | Examples |
|---|---|
| Zonal | Compute Engine VM, zonal persistent disk, zonal GKE cluster |
| Regional | Cloud Run service, regional GKE cluster, Cloud SQL with HA, regional bucket, Dataflow job |
| Multi-regional | Cloud Storage multi-region bucket, BigQuery `US`/`EU` datasets, Spanner multi-region configs |
| Global | VPC networks, firewall policies, global load balancers, IAM, images |

A notable difference from AWS and Azure: a **VPC network is global**, and only its subnets are regional. See [VPC](./04-Network/00-vpc.md).

## Resource hierarchy

![Resource hierarchy: organization, folders, projects, resources](./screenshots/archi/structure.png)

- **Organization:** the root node, tied to a Google Workspace or Cloud Identity domain. Without one you only have standalone projects.
- **Folders:** group projects by department, team or environment. Folders can be nested.
- **Projects:** the basic unit for enabling APIs, billing, quotas and most IAM. Every resource belongs to exactly one project.
  - **Project ID:** chosen at creation, globally unique and immutable. This is what CLIs and APIs use.
  - **Project name:** a display label you can change.
  - **Project number:** assigned by Google. It appears in service account emails and some APIs.
- **Inheritance:** IAM allow policies and organization policies set on a node apply to everything below it. A child can add permissions but can't remove ones granted higher up (only deny policies can block them).
- **Billing account:** pays for one or more projects. A project is linked to at most one billing account at a time.

## Shared responsibility

| | You manage | Google manages |
|---|---|---|
| Compute Engine (IaaS) | OS, patches, apps, data, network config, IAM | Hardware, hypervisor, physical network, data centers |
| GKE / Cloud Run / App Engine | Code, containers, data, IAM (and node config on GKE Standard) | Control plane, OS images, scaling infrastructure |
| BigQuery, Pub/Sub, Spanner | Data, schemas, access control, how you query | Everything underneath |

In every model you own your data, identities and who can access what.

## Pricing basics

- **Pay as you go**, with per-second billing for most compute (Compute Engine has a one-minute minimum).
- **Sustained use discounts:** applied automatically when a VM runs for a large part of the month. They only apply to some older machine families (N1, N2, N2D, C2, M1/M2). E2 and the newer families (N4, C3, C4 and others) don't get them.
- **Committed use discounts:** commit for one or three years in exchange for a lower price. Resource-based commitments cover a quantity of vCPU and memory in a region; spend-based commitments cover a dollar amount per hour on services like Cloud SQL, Cloud Run or GKE.
- **Spot VMs:** spare capacity at a large discount. Google can stop them at any time with 30 seconds' notice. They replace the older preemptible VMs.
- **Free tier:** a set of always-free monthly quotas (for example a small e2-micro VM, some Cloud Storage, 1 TB of BigQuery queries) plus a credit for new accounts.
- **Network egress** to the internet and between regions is charged; ingress is free.
- **Cost control:** budgets with alerts (they notify, they don't stop spending), and the **billing export to BigQuery** for detailed analysis. The [governance page](./08-Operations-Governance/01-governance.md) covers this further.

## How you work with it

- **Console** in the browser, **Cloud Shell** (a free VM with `gcloud` preinstalled), the **gcloud CLI**, client libraries and REST APIs. See [Tools](./09-Deployment/02-tools.md).
- Each service has an API that must be **enabled** per project before you use it: `gcloud services enable bigquery.googleapis.com`.
