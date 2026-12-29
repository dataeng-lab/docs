---
title: Scaling
---

# Scaling

There are two levels: the number of **Pods**, and the number of **nodes** to run them on. Usually you automate both.

## Scaling Pods

- **Horizontal** scaling adds Pods. It suits stateless applications.
- **Vertical** scaling gives each Pod more CPU or memory. It suits applications that can't be split.

The **HorizontalPodAutoscaler (HPA)** adjusts the number of replicas to a metric. CPU and memory need the Metrics
Server and **requests** on the containers, because the target is a percentage of the request.

```yaml title="hpa.yaml"
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300     # wait 5 minutes before removing Pods
```

The calculation is simple: `replicas = current replicas × current value ÷ target`, rounded up. With 4 Pods at 90% and a
target of 70%, it asks for 6.

- **Leave some margin.** New Pods need time to start, so a target of 90% reacts too late.
- **Don't scale on memory** unless the application gives it back. Many never do, and the HPA then only goes up.
- **Set `maxReplicas` with the database in mind.** Fifty Pods with ten connections each can bring PostgreSQL down.
- **Remove `replicas` from the manifest** of the Deployment. Otherwise each `apply` resets the number.

### Try it

```bash
kubectl create deployment php-apache --image=registry.k8s.io/hpa-example --port=80
kubectl set resources deployment php-apache --requests=cpu=200m --limits=cpu=500m
kubectl expose deployment php-apache --port=80
kubectl autoscale deployment php-apache --cpu=50% --min=1 --max=10

# Generate load in one terminal
kubectl run load --rm -it --image=busybox:1.36 --restart=Never -- \
    /bin/sh -c "while true; do wget -q -O- http://php-apache; done"

# Watch in another
kubectl get hpa php-apache --watch
```

With an older kubectl that doesn't know `--cpu`, write `--cpu-percent=50`.

If the target shows `<unknown>`, the HPA has no metric. Either the Metrics Server is missing (`kubectl top pods` fails
too), or a container has no CPU request. `kubectl describe hpa` tells you which.

### Scale on events with KEDA

CPU is a poor signal for a consumer. It can be idle, waiting for a slow database, while millions of messages pile up.
**KEDA** scales on the real amount of work, such as Kafka consumer lag or the length of a queue. It can also go down to
zero:

```yaml title="scaledobject.yaml"
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: orders-consumer
  namespace: dev
spec:
  scaleTargetRef:
    name: orders-consumer          # the Deployment
  minReplicaCount: 0
  maxReplicaCount: 12              # the number of partitions
  triggers:
    - type: kafka
      metadata:
        bootstrapServers: kafka-bootstrap.kafka:9092
        consumerGroup: orders-consumer
        topic: orders
        lagThreshold: "1000"       # one replica per 1,000 messages waiting
```

More replicas than partitions are useless: within a consumer group, each partition has only one reader.

KEDA creates an HPA itself, so don't add another one for the same Deployment.

### Scale vertically

The **VerticalPodAutoscaler (VPA)** recommends requests from past usage, or sets them. Many teams only use its
recommendations, with `updateMode: "Off"`, to correct requests that are far from reality. Don't let it act on the same
metric as an HPA: they'd work against each other.

## Scaling nodes

More Pods need more room. When Pods are `Pending` for lack of resources, a node autoscaler adds machines, and removes
those that aren't needed:

| | Cluster Autoscaler | Karpenter |
|---|---|---|
| Adds | Nodes to groups that you defined | The machine type that fits the waiting Pods |
| Works with | Most cloud providers | AWS and Azure mainly |
| Good for | Simple, stable needs | Mixed workloads, Spot, large batch jobs |

Both decide from the **requests**, not from real usage, so requests that are too high cost you money directly.

A new node takes one to several minutes to be ready. For a nightly batch, that's fine. For an API with sudden peaks, keep
some spare capacity.

If a node is never removed although it's nearly empty, a Pod is holding it: one with a
[disruption budget](../04-scheduler/pod-disruption-budget.md#the-budget-that-blocks-everything) that allows nothing, or
one without a controller.
