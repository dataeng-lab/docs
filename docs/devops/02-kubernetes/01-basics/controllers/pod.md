---
sidebar_position: 1
title: Pod
---

# Pod

A **Pod** is one or more containers that share a network address and volumes, and always run on the same node. It's the
smallest thing Kubernetes can run.

```yaml title="pod.yaml"
apiVersion: v1
kind: Pod
metadata:
  name: web
  namespace: dev
  labels:
    app: web
spec:
  containers:
    - name: nginx
      image: nginx:1.27
      ports:
        - name: http
          containerPort: 80
      env:
        - name: APP_ENV
          value: dev
      resources:
        requests:
          cpu: 100m
          memory: 128Mi
        limits:
          memory: 256Mi
```

| Field | What it does |
|---|---|
| `labels` | How [Services](../../05-services-ingress/README.md#service) and controllers find this Pod |
| `image` | Always give a version. `latest` changes without warning, and you can't roll back to it |
| `ports` | Documentation, mostly. The name is useful, because Services and probes can refer to it |
| `resources` | What the scheduler reserves, and the most it can use. See [Resources](../../07-resources/README.md) |

You'll rarely write a Pod yourself, except for a quick test. The same fields appear under `template` in a
[Deployment](./deployment.md) or a [Job](./job.md), and those replace the Pods that are lost.

## Life of a Pod

| Phase | Meaning |
|---|---|
| `Pending` | Accepted, but not running yet: waiting for a node, an image or a volume |
| `Running` | On a node, with at least one container started |
| `Succeeded` | All containers ended with exit code 0 |
| `Failed` | All containers ended, at least one with an error |
| `Unknown` | The node no longer answers |

`CrashLoopBackOff` isn't a phase. It means that a container keeps crashing, and that the kubelet waits longer and longer
before each restart, up to five minutes. See [When a Pod doesn't start](../kubectl/README.md#when-a-pod-doesnt-start).

Two different things can bring your application back:

- **A container crashes:** the kubelet restarts it in the same Pod, according to `restartPolicy`: `Always` (default),
  `OnFailure` or `Never`.
- **The Pod is lost,** with its node for example: only a controller can replace it, with a **new** Pod that has another
  name and IP address. A standalone Pod is gone for good.

So don't keep anything important in the container's file system, and don't rely on a Pod's IP address.

## Several containers in one Pod

Do this only when the containers can't live apart. They're scheduled, scaled and deleted together. An API and its
database belong in two Pods.

### Init containers

**Init containers** run one after the other and must succeed before the main container starts. Use them to wait for a
dependency or prepare files:

```yaml
spec:
  initContainers:
    - name: wait-for-db
      image: busybox:1.36
      command: ["sh", "-c", "until nc -z postgres 5432; do sleep 2; done"]
  containers:
    - name: app
      image: my-registry/app:1.4.0
```

### Sidecars

A **sidecar** runs next to the main container and helps it: it ships its logs, proxies its traffic, or converts its
metrics. Declare it as an init container with `restartPolicy: Always`:

```yaml
spec:
  initContainers:
    - name: log-shipper
      image: fluent/fluent-bit:3.2
      restartPolicy: Always          # this makes it a sidecar
      volumeMounts:
        - name: logs
          mountPath: /var/log/app
          readOnly: true
  containers:
    - name: app
      image: my-registry/app:1.4.0
      volumeMounts:
        - name: logs
          mountPath: /var/log/app
  volumes:
    - name: logs
      emptyDir: {}
```

It starts before the application and stops after it. In a [Job](./job.md), it doesn't prevent the Job from finishing,
which a second ordinary container would do.
