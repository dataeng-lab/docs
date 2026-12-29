---
sidebar_position: 0
title: DevOps for Data Engineers
---

# DevOps for Data Engineers

A pipeline needs somewhere to run: networks, buckets, databases, clusters, permissions. **DevOps** practices treat
that platform like application code. It's written in files, reviewed, versioned, and applied by automation instead
of by clicking in a console.

This section covers the two tools you're most likely to meet, and the secrets management they both depend on:

| Tool | What it manages | You describe |
|---|---|---|
| **Terraform** | Cloud resources: networks, buckets, databases, clusters, IAM | Which resources should exist |
| **Kubernetes** | Containers running on a cluster | Which workloads should be running |
| **HashiCorp Vault** | Secrets and certificates | Who can read or generate which secret |

Terraform and Kubernetes share one idea: they're **declarative**. You write the state you want, and the tool works
out the steps to get there. A common split is to create the cluster with Terraform, then deploy what runs on it
with Helm or Argo CD.

## Where to start

- **New to infrastructure as code:** [Introduction to Terraform](./01-terraform/01-introduction.md), then
  [State](./01-terraform/03-state.md), which is where most accidents happen.
- **New to Kubernetes:** [Architecture](./02-kubernetes/01-basics/README.md), then
  [kubectl](./02-kubernetes/01-basics/kubectl/README.md) and [Workloads](./02-kubernetes/01-basics/controllers/README.md). A
  [local cluster](./02-kubernetes/tools/minikube.md) is enough to practise.
- **Running data tools on Kubernetes:** [Spark on Kubernetes](./02-kubernetes/tools/spark/README.md).
- **Handling secrets:** [HashiCorp Vault](./03-vault.md) and
  [Secrets from Vault in Pods](./02-kubernetes/17-csi-secrets-store/README.md).

For managed Kubernetes on each cloud, see [EKS](../cloud/aws/03-Compute/04-ecs-eks.md),
[GKE](../cloud/gcp/03-Compute/01-gke.md) and [containers on Azure](../cloud/azure/03-Compute/03-containers.md).

:::note
Every password, account ID, host name and bucket name in these pages is a placeholder. Replace them with your own
values, and keep real secrets out of files you commit.
:::
