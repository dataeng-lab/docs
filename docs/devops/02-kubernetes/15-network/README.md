---
title: Network
---

# Cluster Network

Every Pod gets its own IP address and can reach any other Pod directly, on any node and without address translation. A
**network plugin** (CNI), such as Calico or Cilium, makes this work.

## Three networks

| Network | Addresses of | Managed by |
|---|---|---|
| Node network | The machines | Your infrastructure or cloud VPC |
| Pod network | Each Pod | The network plugin |
| Service network | Each `ClusterIP` Service. Virtual, no machine has it | `kube-proxy` or the network plugin |

These ranges must not overlap, with each other or with the networks you connect to (VPN, office, peered VPCs). They're
hard to change later, so plan them before you create the cluster.

Size matters too. On a managed cluster, Pods often take their addresses from the VPC, as on EKS by default. A large Spark
job can start hundreds of Pods at once, and use up a small subnet. New Pods then stay in `ContainerCreating`, with an
error about IP addresses in their events.

## Network policies

By default, every Pod can talk to every other Pod, in all namespaces. If one application is compromised, it can reach
all your databases. A **NetworkPolicy** restricts that.

As soon as a policy selects a Pod, everything that isn't allowed explicitly is refused, in the directions listed under
`policyTypes`. Policies only add up: there's no "deny" rule.

### Start by closing everything

This refuses all traffic in a namespace, then allows DNS, which nearly every Pod needs:

```yaml title="default-deny.yaml"
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
  namespace: dev
spec:
  podSelector: {}                    # all Pods in the namespace
  policyTypes: ["Ingress", "Egress"]
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns
  namespace: dev
spec:
  podSelector: {}
  policyTypes: ["Egress"]
  egress:
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: kube-system
      ports:
        - port: 53
          protocol: UDP
        - port: 53
          protocol: TCP
```

### Then open what you need

Only the API can reach the database:

```yaml title="postgres-policy.yaml"
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: postgres
  namespace: dev
spec:
  podSelector:
    matchLabels:
      app: postgres
  policyTypes: ["Ingress"]
  ingress:
    - from:
        - podSelector:
            matchLabels:
              app: api
      ports:
        - port: 5432
```

With the default deny in place, this is only half of it: the API also needs an **egress** rule towards the database. The
connection must be allowed on both sides.

:::warning One dash changes the meaning
In a `from` list, two separate items mean **or**. Two selectors in the same item mean **and**.

```yaml
from:
  - namespaceSelector:            # Pods of the namespace "etl"
      matchLabels:
        kubernetes.io/metadata.name: etl
    podSelector:                  # AND with the label app=spark
      matchLabels:
        app: spark
```

With a dash in front of `podSelector`, you'd allow every Pod of `etl`, plus the `app=spark` Pods of the current
namespace.
:::

### Check that it works

The network plugin has to support policies. If it doesn't, they're accepted and silently ignored. So test both what
should pass and what shouldn't:

```bash
kubectl run test -n dev --rm -it --restart=Never --image=busybox:1.36 --labels=app=api -- nc -zv -w 3 postgres 5432
kubectl run test -n dev --rm -it --restart=Never --image=busybox:1.36 -- nc -zv -w 3 postgres 5432    # must fail
```

A blocked connection usually ends in a **timeout**. "Connection refused" means that you reached the Pod, but nothing
listens on that port.

Standard policies work with IP addresses, ports and labels. To allow a domain name such as `api.example.com`, or a
single HTTP path, you need the extended policies of Cilium or Calico, or a service mesh.

## Next

[DNS and service discovery](./service-discovery.md): how Pods find each other by name.
