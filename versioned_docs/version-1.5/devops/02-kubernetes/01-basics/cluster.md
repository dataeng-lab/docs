---
sidebar_position: 1
title: Cluster
---

# Cluster

A Kubernetes cluster is a set of machines that run containerized workloads. For what runs on them, see
[the components of a cluster](./README.md#the-cluster).

## Nodes

```bash
kubectl cluster-info
kubectl get nodes -o wide
kubectl describe node NODE_NAME
kubectl get namespaces
kubectl get pods -n kube-system      # the cluster's own components
```

## Contexts

A **context** is a cluster, a user and a default namespace. They're stored in `~/.kube/config`.

```bash
kubectl config get-contexts
kubectl config current-context
kubectl config use-context dev-cluster
kubectl config set-context --current --namespace=dev    # stop typing -n dev
```

:::warning
Check the context before you change anything. Applying to production by accident is a classic. That file also gives
access to your clusters, so treat it as a secret.
:::

## Namespaces

A **namespace** divides a cluster into separate spaces, by team, application or environment. Names have to be
unique only within a namespace, and permissions and quotas are set per namespace.

```yaml title="namespace.yaml"
apiVersion: v1
kind: Namespace
metadata:
  name: dev
  labels:
    environment: dev
```

A namespace isn't a security wall by itself. By default, Pods can still talk to Pods in other namespaces. Add
[network policies](../15-network/README.md#network-policies) and [RBAC](../09-rbac/README.md) to isolate them.

No cluster yet? [Create one on your laptop](../tools/minikube.md).
