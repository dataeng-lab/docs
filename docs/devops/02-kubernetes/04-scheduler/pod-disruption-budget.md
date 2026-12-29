---
sidebar_position: 3
title: Pod Disruption Budgets
---

# Pod Disruption Budgets

Pods are stopped for two kinds of reasons:

- **Voluntary** disruptions are planned: draining a node, upgrading the cluster, removing a node that's no longer needed.
- **Involuntary** ones aren't: hardware failure, a kernel crash, a Spot machine taken back.

A **PodDisruptionBudget (PDB)** limits the first kind. It says how many Pods of an application must stay up, and
Kubernetes evicts them one by one, waiting for the replacements:

```yaml title="pdb.yaml"
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: web
  namespace: dev
spec:
  maxUnavailable: 1
  selector:
    matchLabels:
      app: web
  unhealthyPodEvictionPolicy: AlwaysAllow    # a broken Pod doesn't block the drain
```

Set one of these two fields, as a number or a percentage:

| Field | Says | Good for |
|---|---|---|
| `maxUnavailable` | How many may be down | Most applications. It stays right when the number of replicas changes |
| `minAvailable` | How many must stay up | Systems with a quorum: 2 out of 3 for Kafka controllers or etcd |

```bash
kubectl get pdb -n dev       # ALLOWED DISRUPTIONS: how many Pods can be evicted now
```

## Drain a node

```bash
kubectl cordon NODE                                          # no new Pods
kubectl drain NODE --ignore-daemonsets --delete-emptydir-data
kubectl uncordon NODE
```

`drain` marks the node, then evicts its Pods while respecting the budgets. Cluster upgrades and node autoscalers do the
same.

## The budget that blocks everything

If `ALLOWED DISRUPTIONS` is always 0, no Pod can ever be evicted. The drain waits forever, and so does the cluster
upgrade. The usual causes:

- `minAvailable` equal to the number of replicas, or `maxUnavailable: 0`,
- a budget of `minAvailable: 1` on an application with a **single replica**,
- Pods that are never ready. `AlwaysAllow` above solves this one.

An application with one replica can't be moved without a short interruption. Accept it and don't set a budget, or run two
replicas.

## What a PDB doesn't do

- It doesn't protect against failures. For that, [spread the replicas](./taint-tolerations.md#spread-the-replicas).
- It doesn't apply to rolling updates, which follow the
  [`maxUnavailable`](../01-basics/controllers/deployment.md#how-an-update-works) of the Deployment.
- It doesn't apply if someone deletes the Pods directly.

For a long job that shouldn't be moved, such as a Spark driver, tell the autoscaler to leave it alone. Add an annotation
to the Pod: `karpenter.sh/do-not-disrupt: "true"` with Karpenter, or
`cluster-autoscaler.kubernetes.io/safe-to-evict: "false"` with Cluster Autoscaler.
