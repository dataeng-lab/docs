---
title: Basics
---

# Kubernetes Basics

**Kubernetes** runs containers across a group of machines and keeps them running. A container packages an
application with its dependencies, but on its own it doesn't restart after a crash, move off a failed server, or
scale. Kubernetes adds that:

- **Scheduling:** picks a machine with enough CPU and memory.
- **Self-healing:** replaces containers that crash and moves work off failed machines.
- **Scaling:** adds or removes copies.
- **Service discovery and load balancing:** gives a group of containers one stable name.
- **Rollouts and rollbacks:** updates an application gradually, and goes back if it fails.

You describe the result you want in YAML ("three copies of this image"), and Kubernetes keeps comparing it with
reality and correcting the difference. That loop is called **reconciliation**.

## The cluster

A **cluster** is a **control plane**, which decides, and **worker nodes**, which run your containers in **Pods**.

![Kubernetes cluster: kubectl, CI and Argo CD call the API server in the control plane. The scheduler and the controllers work through the API server, which alone reads and writes etcd. On each worker node, the kubelet watches the API server and runs Pods, and kube-proxy handles Service traffic](./img/cluster-architecture.excalidraw.svg)

### Control plane

| Component | Role |
|---|---|
| `kube-apiserver` | The entry point for everything. Authenticates requests, validates objects, saves them |
| `etcd` | Key-value database that holds the cluster state. Losing it means losing the cluster, so back it up |
| `kube-scheduler` | Chooses a node for each new Pod |
| `kube-controller-manager` | Runs the control loops: for Deployments, Jobs, nodes and so on |
| `cloud-controller-manager` | Talks to the cloud provider, for example to create a load balancer |

### Worker nodes

| Component | Role |
|---|---|
| `kubelet` | Starts the Pods assigned to its node and reports their status |
| `kube-proxy` | Sets the network rules that send Service traffic to Pods. Some network plugins, such as Cilium, can replace it |
| Container runtime | Pulls images and runs containers. Usually `containerd` or CRI-O |

:::note
Kubernetes no longer uses Docker as a runtime (since version 1.24), but images built with Docker work unchanged.
:::

With a managed service such as [EKS](../../../cloud/aws/03-Compute/04-ecs-eks.md) or
[GKE](../../../cloud/gcp/03-Compute/01-gke.md), the provider runs the control plane and you look after the workloads,
and sometimes the nodes.

## What happens when you deploy

1. `kubectl apply` sends a Deployment to the API server, which stores it in etcd.
2. The Deployment controller sees it and creates a ReplicaSet, which creates Pods.
3. The scheduler assigns each Pod to a node.
4. The kubelet on that node pulls the image and starts the containers.
5. If a Pod dies, the ReplicaSet controller notices that one is missing and creates another.

No component gives orders to another. Each one watches the API server and does its own part.

## Next

- [Cluster](./cluster.md): nodes, contexts and namespaces
- [kubectl](./kubectl/README.md): the commands you'll use every day
- [Controllers](./controllers/README.md): Pods, Deployments, Jobs and the others
