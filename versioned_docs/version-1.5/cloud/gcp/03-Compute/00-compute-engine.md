# Compute Engine

Compute Engine is Google Cloud's virtual machine service (IaaS). You choose the machine type, disk and image, and you manage the OS and everything on it. Use it when you need full control of the machine, software that doesn't fit in containers, or steady workloads where VMs with committed use discounts are the cheapest option.

## Machine families

A machine type name reads as `family-type-vCPUs`, for example `n2-standard-8` (N2 family, standard memory ratio, 8 vCPUs). `highmem` and `highcpu` variants change the memory per vCPU.

| Family | Series | Use for |
|---|---|---|
| General purpose | E2 (cheapest, shared-core options), N2, N2D, N4, C3, C4, Tau T2D, Tau T2A (Arm) | Web and app servers, small databases, dev environments, most workloads |
| Compute optimized | C2, H3 | CPU-bound work: HPC, gaming servers, batch processing |
| Memory optimized | M-series (M1, M2, M3) | Large in-memory databases such as SAP HANA |
| Accelerator optimized | A2, A3 (NVIDIA A100/H100), G2 (L4) | ML training and inference, graphics |

- **Custom machine types** let you pick vCPUs and memory independently on N- and E2-series when no predefined shape fits.
- Not every series is available in every zone. Check before you design around one.

## Pricing

- Billed per second, with a one-minute minimum.
- **Sustained use discounts** apply automatically to some older families (N1, N2, N2D, C2, M1, M2) when a VM runs for a large part of the month. Newer series (E2, C3, C4, N4) don't get them.
- **Committed use discounts (CUDs):** commit to resources or spend for 1 or 3 years for a lower price.
- **Spot VMs:** large discount, but Google can stop them at any time when it needs the capacity. You get about 30 seconds of notice. There's no maximum run time.

:::note
Preemptible VMs are the older version of Spot VMs. They are always stopped after 24 hours. Use Spot VMs for new work.
:::

- Spot VMs suit batch jobs, CI runners and fault-tolerant workers (for example Dataproc secondary workers). Not databases or anything that can't be interrupted.

## Disks and images

- Every VM has a **boot disk** created from an **image**: public images (Debian, Ubuntu, RHEL, Windows...), your own custom images, or machine images (a full VM backup including all disks and configuration).
- Attach extra Persistent Disks or Hyperdisks for data, or Local SSDs for scratch space. See [Block and file storage](../02-Storage/01-block-and-file-storage.md).

## Startup scripts and metadata

- A **startup script** runs on every boot. Set it with the `startup-script` metadata key, or `startup-script-url` pointing to Cloud Storage.
- The **metadata server** at `http://metadata.google.internal/computeMetadata/v1/` (header `Metadata-Flavor: Google`) gives the VM its project, zone, custom metadata and short-lived access tokens for its service account.

## Identity and access

- Each VM runs as a **service account**. Code on the VM uses it automatically through the metadata server. No keys to manage.
- Grant the service account the IAM roles it needs. **Access scopes** are a legacy, coarser limit; set them to "cloud-platform" and control access with IAM instead. See [IAM](../01-Security/00-iam.md).
- Avoid the default Compute Engine service account (it has the broad Editor role in many projects). Create a dedicated one per workload.
- For SSH, use **OS Login** (ties SSH access to IAM users) and **IAP TCP forwarding** so VMs don't need public IPs or open port 22 to the internet.

## Managed instance groups

A **managed instance group (MIG)** is a set of identical VMs created from an **instance template**.

- **Autoscaling** on CPU, load balancer usage, Cloud Monitoring metrics or a schedule.
- **Autohealing:** a health check recreates VMs that stop responding.
- **Regional MIGs** spread VMs across zones in a region, so one zone failing doesn't take down the group. Prefer them over zonal MIGs for production.
- **Rolling updates:** roll out a new template gradually, with surge and max-unavailable settings, or canary a share of instances.
- Usually sit behind a load balancer. See [Load balancing](../04-Network/01-load-balancing-cdn.md).

An **unmanaged instance group** is just a list of existing, possibly different, VMs that you want to put behind a load balancer. No autoscaling, autohealing or rolling updates.

## Other options

- **Live migration:** during host maintenance Google moves running VMs to another host without rebooting them. VMs with GPUs or some special hardware are stopped instead.
- **Sole-tenant nodes:** dedicated physical hosts, for licensing or compliance.
- **Shielded VMs** (secure boot, integrity monitoring) are the default. **Confidential VMs** also encrypt memory while in use.

## Example

```bash
gcloud auth list
gcloud config set project my-project
gcloud config set compute/region us-central1
gcloud config set compute/zone us-central1-f

gcloud compute instances create web-1 \
  --machine-type=e2-medium \
  --image-family=debian-12 --image-project=debian-cloud \
  --metadata=startup-script='#! /bin/bash
apt-get update && apt-get install -y nginx'

# SSH through IAP, no public IP needed
gcloud compute ssh web-1 --tunnel-through-iap
```

## Gotchas

- A stopped VM costs nothing for CPU and memory, but its disks and reserved static IPs are still billed.
- External IPs are ephemeral by default and change on stop/start. Reserve a static IP if something depends on it.
- New projects have quotas on vCPUs, GPUs and IPs per region. Request increases before a launch.
