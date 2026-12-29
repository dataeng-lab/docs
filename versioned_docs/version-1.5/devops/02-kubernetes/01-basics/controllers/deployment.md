---
sidebar_position: 2
title: Deployment
---

# Deployment

A **Deployment** runs identical Pods and handles updates. It creates a [ReplicaSet](./replicaset.md) for each version
of the Pod template, and the ReplicaSet keeps the right number of Pods running. Use it for anything stateless: an API,
a web server, a Kafka consumer.

```yaml title="deployment.yaml"
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  namespace: dev
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web          # must match the labels in the template
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0
      maxSurge: 1
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.27
          ports:
            - name: http
              containerPort: 80
          readinessProbe:
            httpGet:
              path: /
              port: http
```

The `selector` can't be changed after creation. Keep it short and stable, and don't put a version number in it.

## How an update works

A rollout starts when the Pod template changes, for example the image tag. Changing `replicas` doesn't start one.

With the settings above, Kubernetes:

1. creates one new Pod (`maxSurge: 1`),
2. waits until it's **ready**,
3. removes one old Pod, and starts again until all three are replaced.

Because `maxUnavailable` is 0, there are always three Pods serving traffic. This works only if you have a
[readiness probe](../../06-observability/README.md). Without one, a Pod counts as ready as soon as its process starts,
and a broken version can replace a working one.

```bash
kubectl set image deployment/web nginx=nginx:1.28 -n dev
kubectl rollout status deployment/web -n dev      # wait for the end, useful in CI
```

If you keep manifests in Git, change the tag there and run `kubectl apply` instead of `set image`.

## When an update fails

If the new Pods never become ready, the rollout stops there. The old Pods keep serving, so users notice nothing. After
10 minutes (`progressDeadlineSeconds`), `rollout status` ends with an error. Kubernetes doesn't roll back by itself:

```bash
kubectl get pods -n dev                           # the new ones, not ready
kubectl describe pod POD -n dev                   # why
kubectl rollout history deployment/web -n dev
kubectl rollout undo deployment/web -n dev        # back to the previous version
```

A rollback restores the Pod template, and nothing else. If the new version also changed a ConfigMap or the database
schema, you have to handle that yourself.

## Strategies

| Strategy | How | Use it when |
|---|---|---|
| **RollingUpdate** (default) | Replaces Pods gradually | Two versions can run side by side for a few minutes |
| **Recreate** | Stops everything, then starts the new version | They can't, or the Pods share a `ReadWriteOnce` volume. There's downtime |
| **Blue/green** | Starts a full second set, then switches the traffic | You want an instant switch back |
| **Canary** | Sends a small share of traffic to the new version first | You want to test with real users |

The last two aren't built in. You get them with two Deployments and
[weighted routing](../../05-services-ingress/README.md#gateway-api), or with a tool such as Argo Rollouts.

## Other everyday commands

```bash
kubectl scale deployment/web --replicas=5 -n dev
kubectl rollout restart deployment/web -n dev     # new Pods, same version
kubectl rollout pause deployment/web -n dev       # group several changes into one rollout
kubectl rollout resume deployment/web -n dev
```

`rollout restart` is the clean way to reload a changed ConfigMap or Secret. To change the number of replicas
automatically, see [Scaling](../../08-scaling/README.md).
