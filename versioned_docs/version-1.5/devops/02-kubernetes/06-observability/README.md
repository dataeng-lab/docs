---
title: Probes
sidebar_label: Observability
---

# Probes and Clean Shutdown

A running process isn't necessarily a working application. It may still be loading, be overloaded, or be stuck.
**Probes** let the kubelet check:

| Probe | Question | If it fails |
|---|---|---|
| **Startup** | Has it finished starting? | The other probes wait. After too many failures, the container is restarted |
| **Readiness** | Can it take traffic right now? | Removed from the Service until it recovers. No restart |
| **Liveness** | Is it stuck for good? | The container is restarted |

```yaml
containers:
  - name: api
    image: my-registry/api:1.4.0
    ports:
      - name: http
        containerPort: 8080
    startupProbe:
      httpGet:
        path: /health
        port: http
      periodSeconds: 5
      failureThreshold: 30       # up to 150 seconds to start
    readinessProbe:
      httpGet:
        path: /ready
        port: http
      periodSeconds: 10
      timeoutSeconds: 3
    livenessProbe:
      httpGet:
        path: /health
        port: http
      periodSeconds: 10
      timeoutSeconds: 3
      failureThreshold: 3        # restarted after about 30 seconds
```

By default, a probe runs every 10 seconds, **times out after 1 second**, and fails after 3 bad answers in a row. One
second is short for an application under load, so set `timeoutSeconds` yourself.

## Which ones do you need?

- **Readiness:** always, for anything behind a Service.
  [Rolling updates](../01-basics/controllers/deployment.md#how-an-update-works) depend on it too.
- **Startup:** if the application takes more than a few seconds to start, as many Java ones do.
- **Liveness:** only if the application can hang without exiting. If it crashes when something goes wrong, Kubernetes
  already restarts it, and a badly tuned liveness probe does more harm than good.

**Don't check dependencies in the liveness probe.** If it queries the database and the database slows down,
Kubernetes restarts every replica at once, and a slowdown becomes an outage. Dependencies belong in the readiness
probe, if anywhere.

## Without an HTTP server

A probe can also open a TCP connection (`tcpSocket`), call a gRPC health service (`grpc`) or run a command (`exec`).

A Kafka consumer or a queue worker often has no port at all. Have it touch a file after each batch, and check that the
file is recent:

```yaml
livenessProbe:
  exec:
    command: ["sh", "-c", "test -n \"$(find /tmp/alive -mmin -5)\""]    # changed in the last 5 minutes
  periodSeconds: 60
```

Touch it when there's nothing to read too. Otherwise a quiet topic looks like a stuck consumer.

## Stopping cleanly

Pods are stopped all the time: updates, scaling, node upgrades. When a Pod is deleted, two things happen **at the same
time**:

- its containers receive `SIGTERM`, and are killed after `terminationGracePeriodSeconds` (30 by default),
- it's removed from the Service, which takes a moment to reach every node.

So a few requests can still arrive after `SIGTERM`. An application that stops immediately returns errors during each
deployment. A short pause fixes that:

```yaml
spec:
  terminationGracePeriodSeconds: 60      # must cover the pause and the shutdown
  containers:
    - name: api
      image: my-registry/api:1.4.0
      lifecycle:
        preStop:
          sleep:
            seconds: 5                   # keep serving while the traffic moves away
```

Then handle the signal in your code: finish the current request, commit the offsets, close the connections.

If your application never receives `SIGTERM`, look at the Dockerfile. With `CMD python app.py`, the shell gets the
signal and may not pass it on. Write `CMD ["python", "app.py"]`.

## When a probe fails

```bash
kubectl describe pod POD -n dev                  # "Readiness probe failed: ..." with the reason
kubectl get pod POD -n dev -o jsonpath='{.status.containerStatuses[0].lastState}'
```

| What you see | Likely cause |
|---|---|
| Restarts during startup | No startup probe, or not enough time |
| Restarts under load | The liveness probe times out |
| `Running` but never ready | Wrong path or port, or a dependency is down |
| Exit code 137 | Killed: out of memory, or it didn't stop within the grace period |

## The rest of observability

Probes only tell Kubernetes what to do. To understand what's going on, you also need:

- **metrics and alerts:** Prometheus and Grafana are the usual choice,
- **logs:** a tool that keeps them, such as Loki or Elasticsearch. `kubectl logs` only shows Pods that still exist,
- **events:** `kubectl get events`. They're deleted after an hour by default, so export them if you need a history.
