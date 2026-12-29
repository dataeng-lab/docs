---
sidebar_position: 1
title: Taints and Tolerations
---

# Scheduling, Taints and Tolerations

The **scheduler** chooses a node for each new Pod, in two steps:

1. **Filter:** remove the nodes that can't run it: not enough free CPU or memory, wrong labels, a taint, a volume in
   another zone.
2. **Score:** rank the others, and pick the best one.

"Free" means not yet promised to other Pods. The scheduler adds up the
[requests](../07-resources/README.md#requests-and-limits), not the real usage. A node can look full while it's idle.

The choice is made once. A running Pod doesn't move when a better node appears.

You can influence this choice in several ways:

| Mechanism | Says | Set on |
|---|---|---|
| Taints and tolerations | Keep Pods away, unless they tolerate it | Node and Pod |
| `nodeSelector`, node affinity | Run only on, or preferably on, nodes with these labels | Pod |
| Pod affinity and anti-affinity | Run near, or away from, these other Pods | Pod |
| Topology spread constraints | Spread evenly over zones or nodes | Pod |

## Taints and tolerations

A **taint** on a node repels Pods. A **toleration** on a Pod lets it ignore the taint.

```bash
kubectl taint nodes gpu-node-1 dedicated=gpu:NoSchedule     # add
kubectl taint nodes gpu-node-1 dedicated=gpu:NoSchedule-    # remove
kubectl get nodes -o custom-columns='NAME:.metadata.name,TAINTS:.spec.taints[*].key'
```

| Effect | What happens to Pods without the toleration |
|---|---|
| `NoSchedule` | Not scheduled on the node |
| `PreferNoSchedule` | Avoided if possible |
| `NoExecute` | Not scheduled, and those already running are evicted |

A toleration **allows** a Pod on the node, but doesn't send it there. To reserve nodes for a workload, combine the two,
after labelling the node (`kubectl label node gpu-node-1 dedicated=gpu`):

```yaml
spec:
  nodeSelector:
    dedicated: gpu            # go there
  tolerations:                # and be accepted
    - key: dedicated
      operator: Equal
      value: gpu
      effect: NoSchedule
```

Kubernetes uses taints itself. When a node stops answering, it gets the taint `node.kubernetes.io/unreachable` with the
effect `NoExecute`. Pods tolerate it for 300 seconds by default, which is why they take about five minutes to restart
elsewhere. To react faster, set your own `tolerationSeconds`:

```yaml
spec:
  tolerations:
    - key: node.kubernetes.io/unreachable
      operator: Exists
      effect: NoExecute
      tolerationSeconds: 60
```

## Node affinity

`nodeSelector` covers simple cases. **Node affinity** adds preferences and lists of values. This Pod must run on an
amd64 node, and prefers the zone `eu-west-1a`:

```yaml
spec:
  affinity:
    nodeAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
        nodeSelectorTerms:
          - matchExpressions:
              - key: kubernetes.io/arch
                operator: In
                values: ["amd64"]
      preferredDuringSchedulingIgnoredDuringExecution:
        - weight: 50
          preference:
            matchExpressions:
              - key: topology.kubernetes.io/zone
                operator: In
                values: ["eu-west-1a"]
```

The names are long but literal: `required` is a rule, `preferred` a wish, and `IgnoredDuringExecution` means that Pods
already running stay where they are.

## Spread the replicas

Three replicas on the same node all disappear with it. **Topology spread constraints** distribute them:

```yaml
spec:
  topologySpreadConstraints:
    - maxSkew: 1                                  # at most one more Pod than in the emptiest zone
      topologyKey: topology.kubernetes.io/zone
      whenUnsatisfiable: ScheduleAnyway           # a preference
      labelSelector:
        matchLabels:
          app: web
    - maxSkew: 1
      topologyKey: kubernetes.io/hostname
      whenUnsatisfiable: DoNotSchedule            # a strict rule
      labelSelector:
        matchLabels:
          app: web
```

For databases, **pod anti-affinity** is stricter: never two of these Pods on one node.

```yaml
spec:
  affinity:
    podAntiAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
        - topologyKey: kubernetes.io/hostname
          labelSelector:
            matchLabels:
              app: postgres
```

With a strict rule, you need at least as many nodes as replicas. Otherwise the last Pods stay `Pending`.

## Spot nodes for Spark

Spot machines cost much less, but the provider can take them back at any time. Spark can recompute the work of a lost
executor, but losing the driver kills the job. So:

- run **executors** on Spot nodes, with a `nodeSelector` and a toleration,
- keep the **driver** on regular nodes.

The label depends on the platform: `eks.amazonaws.com/capacityType: SPOT` on EKS node groups,
`karpenter.sh/capacity-type: spot` with Karpenter, `cloud.google.com/gke-spot: "true"` on GKE. AKS taints its Spot nodes
itself. Elsewhere, add the taint, so that nothing else lands on them by accident.

## Why is my Pod Pending?

The answer is in the events of the Pod:

```bash
kubectl describe pod POD -n dev
```

```text
Warning  FailedScheduling  0/5 nodes are available: 1 node(s) had untolerated taint {dedicated: gpu},
4 Insufficient memory.
```

| Message | What to do |
|---|---|
| `Insufficient cpu` or `memory` | Lower the requests if they're too high, or add nodes |
| `had untolerated taint` | Add a toleration, if the Pod really belongs there |
| `didn't match Pod's node affinity/selector` | Check the labels: `kubectl get nodes --show-labels` |
| `had volume node affinity conflict` | The disk is in another zone. Use `WaitForFirstConsumer` in the [StorageClass](../03-storages/README.md#dynamic-provisioning) |
| `didn't match pod anti-affinity rules` | More replicas than nodes |
