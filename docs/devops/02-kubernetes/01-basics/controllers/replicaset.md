---
sidebar_position: 3
title: ReplicaSet
---

# ReplicaSet

A **ReplicaSet** keeps a number of identical Pods running. If one disappears, it creates another.

You rarely create one yourself. A [Deployment](./deployment.md) creates a ReplicaSet for each
version of the application and moves the Pods from the old one to the new one.

It finds its Pods by label:

- `spec.selector` says which Pods belong to it,
- `spec.template.metadata.labels` sets the labels of the Pods it creates,
- the two must match, or the API server rejects the object.

```bash
kubectl get replicasets -n dev
kubectl describe replicaset REPLICASET_NAME -n dev
```

After an update, the old ReplicaSets stay with zero Pods. `kubectl rollout undo` needs them, and
`revisionHistoryLimit` on the Deployment sets how many are kept (10 by default).

Don't scale a ReplicaSet that belongs to a Deployment: the Deployment sets it back. Scale the Deployment instead.
