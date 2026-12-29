---
title: Resources
---

# Requests, Limits and Quotas

## Requests and limits

- A **request** is what the container is guaranteed. The scheduler uses it to find a node with enough room.
- A **limit** is the most it can use.

```yaml
resources:
  requests:
    cpu: 250m          # a quarter of a core
    memory: 512Mi
  limits:
    memory: 512Mi
```

CPU is counted in cores: `1000m` is one core. Memory is counted in bytes, with `Mi` and `Gi`. Watch the suffix: `512m`
of memory is valid, and means half a byte.

Going over a limit has different effects:

- **CPU:** the container is slowed down (throttled). It keeps running.
- **Memory:** it's killed (`OOMKilled`, exit code 137), then restarted.

Advice for most workloads:

- **Always set requests.** Without them, the scheduler works blind and nodes get overloaded.
- **Set the memory limit equal to the request**, so the Pod can't use memory that others were promised.
- **Be careful with CPU limits.** They can slow an application down even when the node is idle. Many teams leave
  them out and rely on requests.

## Find the right values

Measure rather than guess:

```bash
kubectl top pods -n dev --containers             # now, needs Metrics Server
kubectl describe node NODE                       # "Allocated resources": what's already promised
```

`kubectl top` only shows the present. With a tool that keeps the history, such as Prometheus, look at one or two weeks,
including the busiest day:

- **memory request:** the highest usage, plus a margin of 20% or so,
- **CPU request:** the usual usage, not the peak. If there's spare CPU on the node, the container can use it.

Requests are also what you pay for: a node is full when its requests are, even if it does nothing.

Since Kubernetes 1.35, you can change the resources of a running Pod
[without recreating it](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/). It's handy
in an emergency, but update the manifest too, or the next Pod will have the old values:

```bash
kubectl patch pod POD -n dev --subresource resize --type strategic \
    -p '{"spec":{"containers":[{"name":"app","resources":{"requests":{"cpu":"500m"}}}]}}'
```

### Java and Spark

The limit covers **all** the memory of the container, not only the Java heap. By default, a JVM uses a quarter of the
limit for its heap, which wastes most of it. Set it as a percentage, and leave room for the rest (threads, buffers,
metaspace):

```yaml
env:
  - name: JAVA_TOOL_OPTIONS
    value: "-XX:MaxRAMPercentage=75"
```

Spark calculates it for you: the Pod gets `spark.executor.memory` plus an overhead. If executors are `OOMKilled`, raise
`spark.executor.memoryOverhead`, especially with PySpark, whose Python processes live outside the heap.

## Who is evicted first

When a node runs out of memory, the kubelet evicts Pods. The **quality of service** class, which comes from the requests
and limits, gives an idea of the order:

| Class | When | Evicted |
|---|---|---|
| `BestEffort` | Nothing is set | First |
| `Burstable` | Something is set, but it isn't `Guaranteed` | Next, starting with those that go furthest over their request |
| `Guaranteed` | Requests equal limits, for CPU and memory, in every container | Last |

```bash
kubectl get pod POD -n dev -o jsonpath='{.status.qosClass}'
```

A Pod that stays within its memory request is rarely evicted, whatever its class. That's one more reason to set it.

## Limits per namespace

A **ResourceQuota** caps the total for a namespace, so that one team can't take the whole cluster. An object that would
go over it is refused:

```yaml title="quota.yaml"
apiVersion: v1
kind: ResourceQuota
metadata:
  name: team-quota
  namespace: dev
spec:
  hard:
    requests.cpu: "10"
    requests.memory: 20Gi
    limits.memory: 40Gi
    pods: "50"
```

A **LimitRange** sets defaults for containers that don't specify anything. You need one with a quota: once a quota
covers memory, a Pod without a memory request is rejected.

```yaml title="limitrange.yaml"
apiVersion: v1
kind: LimitRange
metadata:
  name: defaults
  namespace: dev
spec:
  limits:
    - type: Container
      defaultRequest:
        cpu: 100m
        memory: 128Mi
      default:                 # default limit
        memory: 256Mi
```

```bash
kubectl describe quota -n dev       # used and allowed
```

When a quota is reached, a Deployment doesn't show an error: it only has fewer Pods than it should. The reason is in the
events of its **ReplicaSet**:

```bash
kubectl describe replicaset -n dev -l app=web        # "exceeded quota: team-quota"
```
