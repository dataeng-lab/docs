# Google Kubernetes Engine (GKE)

GKE is Google's managed Kubernetes. Google runs the control plane (API server, etcd, scheduler) and, depending on the mode, the nodes too. Use it when you want Kubernetes itself: many services, custom controllers, portable manifests, or workloads that need more control than Cloud Run gives.

## Autopilot or Standard

| | Autopilot | Standard |
|---|---|---|
| Nodes | Google provisions, sizes, patches and scales them | You create and manage node pools |
| Billing | Per pod: the CPU, memory and storage your pods request | Per node VM, whether pods use it or not |
| Control | Some restrictions (no privileged pods by default, no SSH to nodes) | Full control of node configuration |
| Best for | Most new clusters; teams that don't want to run nodes | Special hardware, custom node setups, tight bin-packing to cut cost |

Autopilot is not "serverless Kubernetes" in the scale-to-zero sense: the cluster still exists and is billed (a cluster management fee applies to both modes, with a free tier for one cluster). You just stop managing nodes.

## Cluster layout

- **Zonal cluster:** one control plane in one zone. Cheaper, but a zone outage or upgrade makes the API unavailable.
- **Regional cluster:** control plane replicas and nodes in three zones. Use it for production. Autopilot clusters are always regional.
- **Node pools** (Standard): groups of nodes with the same machine type and settings. Typical setup: one general pool, plus pools for GPUs or Spot VMs.

## Scaling

- **Horizontal Pod Autoscaler:** adds pods based on CPU, memory or custom metrics.
- **Vertical Pod Autoscaler:** adjusts pod requests based on actual usage.
- **Cluster autoscaler** (Standard): adds or removes nodes when pods can't be scheduled or nodes sit idle.
- **Node auto-provisioning** (Standard): creates new node pools with the right shape for pending pods.
- **Spot node pools:** cheap nodes for fault-tolerant work. Pods must tolerate being evicted.

## Upgrades

- Clusters are enrolled in a **release channel** (Rapid, Regular, Stable, or Extended). GKE upgrades the control plane and nodes automatically within that channel.
- Control upgrades with **maintenance windows** and exclusions, and node upgrade strategies (surge or blue-green).

## Networking

- **VPC-native clusters** give pods and services IP addresses from secondary ranges of the subnet (alias IPs), so pods are routable in the VPC. It's the default.
- **Private clusters:** nodes have only internal IPs. The control plane endpoint can be private too.
- Expose services with **Gateway API** or **Ingress**, both backed by Cloud Load Balancing, or a `LoadBalancer` service for L4.
- **Network policies** restrict pod-to-pod traffic.

## Identity and images

- **Workload Identity Federation for GKE** maps a Kubernetes service account to IAM, so pods call Google APIs without service account keys. Don't put keys in secrets, and don't rely on the node's service account.
- Store images in **Artifact Registry**.

:::note
Container Registry (`gcr.io`) stopped accepting writes on March 18, 2025 and reads on May 20, 2025. Artifact Registry replaces it. `gcr.io` paths that Google itself hosts on Artifact Registry, like the sample image below, still work.
:::

## Observability

- Logs and metrics go to Cloud Logging and Cloud Monitoring (formerly Stackdriver) by default. Managed Service for Prometheus collects Prometheus metrics.

## GKE Enterprise

GKE Enterprise (formerly Anthos) adds fleet management across many clusters, including clusters on other clouds and on-premises: config sync, policy controller and service mesh.

## Example

```bash
gcloud config set compute/region us-central1

# Autopilot cluster (regional)
gcloud container clusters create-auto lab-cluster --region=us-central1

# Or a small Standard zonal cluster
# gcloud container clusters create lab-cluster --zone=us-central1-f --machine-type=e2-medium

gcloud container clusters get-credentials lab-cluster --region=us-central1

kubectl create deployment hello-server --image=gcr.io/google-samples/hello-app:1.0
kubectl expose deployment hello-server --type=LoadBalancer --port 8080
kubectl get service hello-server

gcloud container clusters delete lab-cluster --region=us-central1
```

## When not to use it

- A handful of stateless HTTP services or jobs: Cloud Run is simpler and scales to zero.
- No one on the team wants to own Kubernetes upgrades, manifests and networking.
