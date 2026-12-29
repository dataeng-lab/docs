---
title: Controllers
---

# Controllers

You rarely create Pods directly. You create a **controller**, and it creates and replaces the Pods for you.

To choose one, ask what the application needs:

1. Does the work **end**? Use a **Job**, or a **CronJob** if it's on a schedule.
2. Must it run on **every node**? Use a **DaemonSet**.
3. Does each copy have **its own data or identity**? Use a **StatefulSet**, or better, an
   [operator](../../12-operator/README.md) made for that system.
4. Otherwise, use a **Deployment**. It's the right answer most of the time.

| Object | Use it for |
|---|---|
| [Pod](./pod.md) | The smallest unit. Usually created by one of the others |
| [Deployment](./deployment.md) | Stateless applications: APIs, web servers, workers |
| [ReplicaSet](./replicaset.md) | Keeping a number of identical Pods. Usually created by a Deployment |
| [StatefulSet](./statefulset.md) | Databases and other applications that need a stable identity and storage |
| [DaemonSet](./daemonset.md) | One Pod per node: log collectors, monitoring agents |
| [Job](./job.md) | Work that ends: a migration, a batch |
| [CronJob](./job.md) | A Job on a schedule |

## What they have in common

All of them have a **Pod template**, under `spec.template`, and create Pods from it. Most also have a **selector**, which
says which Pods are theirs.

Each Pod records its owner, and deleting the owner deletes its Pods too:

```bash
kubectl get pod POD -n dev -o jsonpath='{.metadata.ownerReferences[0].kind}'     # ReplicaSet
kubectl delete deployment web -n dev                      # and its ReplicaSets and Pods
kubectl delete deployment web -n dev --cascade=orphan     # keep the Pods
```

So deleting a Pod never stops an application: its controller creates another one. Delete the controller, or scale it to
zero.

The old [ReplicationController](./replication-controller.md) still exists, but new workloads don't need it.
