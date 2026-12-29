---
title: Service Discovery
---

# DNS and Service Discovery

Pod addresses change all the time, so applications find each other by name. **CoreDNS** runs in the cluster and gives
every [Service](../05-services-ingress/README.md#service) one:

| Name | Works from |
|---|---|
| `web` | The same namespace |
| `web.dev` | Any namespace |
| `web.dev.svc.cluster.local` | Any namespace. The full name |

In configuration files, prefer `web.dev`. The short name changes meaning if the application moves to another namespace,
and could reach a different `web`.

## Who picks the Pod?

- **Server-side:** the client calls one name, and the platform picks a healthy backend. That's a normal Service, and the
  right choice in most cases.
- **Client-side:** the client gets the list of backends and chooses for itself. A **headless** Service
  (`clusterIP: None`) allows that: its name returns the address of every ready Pod.

With a [StatefulSet](../01-basics/controllers/statefulset.md), a headless Service also gives each Pod its own name, such
as `es-0.es.dev.svc.cluster.local`.

### Kafka

Kafka clients use the second model, which causes a classic problem. The client connects to a **bootstrap** address, which
answers with the list of brokers. The client then connects to each broker directly, using the address that the broker
**advertises**.

So a client outside the cluster can reach the bootstrap address and still fail right after, because
`kafka-0.kafka.svc.cluster.local` means nothing to it. The brokers need a second listener that advertises addresses
reachable from outside. [Strimzi](../12-operator/README.md#operators-for-a-data-platform) sets this up for you.

### Long-lived connections

A Service chooses a Pod when a connection **opens**, not for each request. gRPC and HTTP/2 clients keep a single
connection open, so all their requests go to the same Pod, and new replicas stay idle. Use client-side balancing with a
headless Service, or a proxy that understands HTTP/2.

## When a name doesn't resolve

```bash
kubectl run dns --rm -it --restart=Never --image=busybox:1.36 -- nslookup web.dev.svc.cluster.local
kubectl get pods -n kube-system -l k8s-app=kube-dns       # is CoreDNS running?
```

| What you see | Likely cause |
|---|---|
| `NXDOMAIN` | Wrong Service name or namespace |
| Timeout | A [network policy](./README.md#network-policies) blocks DNS, or CoreDNS is down |
| The name resolves, but the connection fails | DNS is fine. Check that the Service [has ready Pods](../05-services-ingress/README.md#when-it-doesnt-answer) |
| Lookups of outside names are slow | See below |

By default, a name with fewer than five dots is first tried with each cluster suffix. Looking up `s3.amazonaws.com` sends
several useless queries before the right one. For applications that make many external calls, end the name with a dot
(`s3.amazonaws.com.`) or lower the threshold:

```yaml
spec:
  dnsConfig:
    options:
      - name: ndots
        value: "2"
```

## Names outside the cluster

CoreDNS only answers inside the cluster. [ExternalDNS](../14-external-dns/README.md) covers the outside: it creates
records in Route 53, Cloud DNS or Azure DNS from your Services and Ingresses.

In the other direction, an `ExternalName` Service gives a name inside the cluster to something outside. Applications then
use `warehouse.dev` in every environment, and only the Service changes:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: warehouse
  namespace: dev
spec:
  type: ExternalName
  externalName: warehouse-dev.example.com
```

It's only a DNS alias. With HTTPS, the certificate of the target has to match the name that the client uses, so this suits
databases better than web APIs.
