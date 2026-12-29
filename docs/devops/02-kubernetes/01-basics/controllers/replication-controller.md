---
sidebar_position: 4
title: ReplicationController
---

# ReplicationController

A **ReplicationController** keeps a number of identical Pods running. It's the ancestor of the
[ReplicaSet](./replicaset.md), and you'll only meet it in old manifests.

| | ReplicationController | Deployment |
|---|---|---|
| Replaces failed Pods, scales | Yes | Yes |
| Rolling updates and rollback | No | Yes |
| Selectors | Equality only (`app=web`) | Also sets (`app in (web, api)`) |

For new workloads, use a [Deployment](./deployment.md). To migrate, create a Deployment with the same Pod template,
check that its Pods are ready, then delete the ReplicationController:

```bash
kubectl get replicationcontrollers -A
kubectl delete replicationcontroller NAME -n dev
```

If a Service sends traffic to both during the migration, make sure that its selector matches the Pods of the
Deployment too.
