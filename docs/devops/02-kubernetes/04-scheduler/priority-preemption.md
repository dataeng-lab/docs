---
sidebar_position: 2
title: Priority and Preemption
---

# Priority and Preemption

By default, all Pods are equal. When the cluster is full, a critical service waits behind a batch job that could have
run later. A **PriorityClass** ranks them:

- Pods with a higher priority are scheduled first.
- If there's no room, the scheduler can evict Pods with a lower priority to make some. That's **preemption**.

## Example

Two classes are enough for most platforms:

```yaml title="priorityclasses.yaml"
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: production-high
value: 100000
description: Services that users depend on
---
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: batch-low
value: -10
preemptionPolicy: Never      # these Pods never evict others
description: Batch jobs that can wait
```

Pods without a class have priority 0, so `batch-low` ranks below them. Use a class in the Pod template:

```yaml
spec:
  priorityClassName: batch-low
  containers:
    - name: export
      image: my-registry/export:1.4.0
```

```bash
kubectl get priorityclasses
```

You'll also see `system-cluster-critical` and `system-node-critical`. They're for the cluster's own components, such as
CoreDNS. Don't use them for applications.

## What an evicted Pod goes through

It gets the normal `SIGTERM` and its grace period, then it's deleted. Its controller creates a new one, which waits for
room. So give a low priority only to work that can be interrupted:

- a job that restarts from the beginning loses everything it had done, so save progress if it runs for hours,
- for Spark, give the **driver** a higher priority than the executors. Losing an executor costs some time, but losing
  the driver costs the job.

[Pod disruption budgets](./pod-disruption-budget.md) are respected where possible, but preemption can go over them.

## Keep it under control

Anyone who can create Pods can use any class, and soon everything is "high". A
[ResourceQuota](../07-resources/README.md#limits-per-namespace) can forbid a class in a namespace:

```yaml title="no-high-priority.yaml"
apiVersion: v1
kind: ResourceQuota
metadata:
  name: no-high-priority
  namespace: dev
spec:
  hard:
    pods: "0"
  scopeSelector:
    matchExpressions:
      - scopeName: PriorityClass
        operator: In
        values: ["production-high"]
```

Priority only shares out what you have. If production Pods keep pushing out the batch jobs, the cluster is too small, or
the jobs should run [on nodes of their own](./taint-tolerations.md#taints-and-tolerations).
