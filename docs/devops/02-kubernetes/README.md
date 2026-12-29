---
title: Kubernetes
---

# Kubernetes

Kubernetes runs containers on a group of machines and keeps them running. New to it? Read
[Basics](./01-basics/README.md), create a [cluster on your laptop](./tools/minikube.md), then follow the order below.

| Topic | Pages |
|---|---|
| **Run applications** | [Basics](./01-basics/README.md), [kubectl](./01-basics/kubectl/README.md), [Controllers](./01-basics/controllers/README.md), [Configuration](./02-configuration/README.md), [Storage](./03-storages/README.md) |
| **Place and size them** | [Taints and tolerations](./04-scheduler/taint-tolerations.md), [Priority](./04-scheduler/priority-preemption.md), [Disruption budgets](./04-scheduler/pod-disruption-budget.md), [Resources](./07-resources/README.md), [Scaling](./08-scaling/README.md) |
| **Connect them** | [Services and Ingress](./05-services-ingress/README.md), [Network](./15-network/README.md), [Service discovery](./15-network/service-discovery.md), [Traefik](./19-traefik/README.md), [ExternalDNS](./14-external-dns/README.md) |
| **Secure them** | [RBAC](./09-rbac/README.md), [Security](./10-security/README.md), [cert-manager](./13-cert-manager/README.md), [Secrets Store CSI](./17-csi-secrets-store/README.md), [Kyverno](./21-keyverno/README.md) |
| **Deploy them** | [Helm](./16-helm-chart/README.md), [Kustomize](./22-kustomize/README.md), [Argo CD](./18-argocd/README.md), [Custom resources](./11-crd/README.md), [Operators](./12-operator/README.md) |
| **Watch and repair them** | [Probes](./06-observability/README.md), [Troubleshooting](./23-troubleshooting/README.md) |
| **Run the cluster** | [Upgrades](./24-upgrades/README.md), [Backup and restore](./25-backup/README.md) |
| **Data workloads** | [Spark](./tools/spark/README.md), [Kafka with Strimzi](./26-strimzi/README.md), [PostgreSQL with CloudNativePG](./27-cloudnativepg/README.md) |
| **Create a cluster** | [minikube and kind](./tools/minikube.md), [kubeadm](./tools/scripts/install-kubernetes.md), [Rancher](./tools/rancher.md), [EKS](../../cloud/aws/03-Compute/04-ecs-eks.md), [GKE](../../cloud/gcp/03-Compute/01-gke.md), [AKS](../../cloud/azure/03-Compute/03-containers.md) |
| **Certification** | [CKAD commands](./certifications/CKAD/command.md) |
