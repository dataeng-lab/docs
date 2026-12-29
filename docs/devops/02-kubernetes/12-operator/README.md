---
title: Operators
---

# Operators

An **operator** is a [CRD](../11-crd/README.md) plus a **controller** that acts on it. It holds the knowledge a person
would otherwise need: how to back up, upgrade or fail over a specific system.

For example, you don't install PostgreSQL replicas one by one. You create a `Cluster` object that says "three
instances", and the operator creates the Pods, sets up replication, and promotes a replica if the primary dies.

## The reconcile loop

The controller works like the built-in ones do for Deployments. It compares what you asked for with what exists, and
corrects the difference:

![The reconcile loop: a user or Argo CD writes the spec of a custom resource. The controller watches it, compares the spec with what really exists, creates, updates or deletes objects such as Pods and Services, then writes the result in the status. The loop runs again after each change, and from time to time](./img/reconcile-loop.excalidraw.svg)

Two properties make this reliable:

- **It's based on state, not on events.** The controller doesn't ask "what just happened?" but "what's missing now?".
  If it was down for an hour, it catches up when it returns.
- **It's idempotent.** Running it twice gives the same result as running it once, so it can retry safely.

It also means that a manual change to an object the operator manages doesn't last. Change the custom resource instead.

## Operators for a data platform

| Operator | Manages |
|---|---|
| **[Strimzi](../26-strimzi/README.md)** | Kafka clusters, topics and users |
| **[CloudNativePG](../27-cloudnativepg/README.md)** | PostgreSQL, with replicas, backups and failover |
| **Spark Operator** | [Spark applications](../tools/spark/README.md#run-it-from-a-manifest) as Kubernetes objects |
| **Flink Kubernetes Operator** | Flink jobs, with savepoints on upgrade |
| **Prometheus Operator** | Prometheus, its targets and its alerts |
| **cert-manager** | [TLS certificates](../13-cert-manager/README.md) |

### Choose one

An operator will run your database, so look at it as closely as at the database itself:

- **What does it automate?** Installation is the easy part. Check backups, restores, failover and version upgrades.
- **Is it alive?** Look at recent releases, open issues, and which Kubernetes versions it supports.
- **What rights does it need?** Many ask for a ClusterRole that can read every Secret. Some can be limited to a few
  namespaces.
- **What if it stops?** Your database should keep running without it, only without repairs or changes.

## Debug one

When a custom resource isn't doing what you expect, look at these three places, in order:

```bash
kubectl describe KIND NAME -n NAMESPACE                    # status, conditions and events
kubectl get events -n NAMESPACE --sort-by=.lastTimestamp
kubectl logs -n OPERATOR_NAMESPACE deployment/OPERATOR
```

If the status is completely empty, the operator probably never saw the object. Check that it's running and that it
watches this namespace.

## Write one

| Tool | Language | Good for |
|---|---|---|
| **Kubebuilder**, **Operator SDK** | Go | Full control, the most common choice |
| **Operator SDK** with Helm | Helm chart | Turning a chart into a simple operator |
| **Operator SDK** with Ansible | Ansible playbooks | Teams that already use Ansible |
| **Kopf** | Python | Small internal operators |

This one uses Kopf. For each [`Switch`](../11-crd/README.md#define-a-type), it keeps a ConfigMap up to date with its
settings:

```python title="switch_operator.py"
import kopf
from kubernetes import client, config
from kubernetes.client.rest import ApiException


@kopf.on.startup()
def connect(**_):
    config.load_config()                      # your kubeconfig, or the service account in the cluster


@kopf.on.resume("datacenter.example.com", "v1", "switches")     # when the operator starts
@kopf.on.create("datacenter.example.com", "v1", "switches")
@kopf.on.update("datacenter.example.com", "v1", "switches", field="spec")
def reconcile(spec, name, namespace, patch, **_):
    config_map = {
        "apiVersion": "v1",
        "kind": "ConfigMap",
        "metadata": {"name": f"{name}-config"},
        "data": {"ports": str(spec["ports"]), "type": spec["type"]},
    }
    kopf.adopt(config_map)                    # owned by the Switch: deleted with it

    api = client.CoreV1Api()
    try:
        api.create_namespaced_config_map(namespace, config_map)
    except ApiException as e:
        if e.status != 409:                   # 409: it already exists
            raise
        api.patch_namespaced_config_map(f"{name}-config", namespace, config_map)

    patch.status["phase"] = "Ready"
```

```bash
pip install kopf kubernetes
kopf run switch_operator.py --namespace=dev       # from your laptop, against the current context
kubectl get switches -n dev                       # PHASE is now Ready
```

In the cluster, it runs as an ordinary Deployment with one replica and a service account that can access only these
objects.

### Do you need one?

An operator is worth it when something must **keep reacting** after the installation. It's also software you have to
run, secure and upgrade. Before writing one, check that something simpler isn't enough:

- to install an application with a few options, use a [Helm chart](../16-helm-chart/README.md),
- to run something on a schedule, use a [CronJob](../01-basics/controllers/job.md),
- to add defaults or refuse bad objects, use [Kyverno](../21-keyverno/README.md).
