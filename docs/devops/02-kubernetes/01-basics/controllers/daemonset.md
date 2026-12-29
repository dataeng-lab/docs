---
sidebar_position: 6
title: DaemonSet
---

# DaemonSet

A **DaemonSet** runs one Pod on every node, or on every node that matches a selector. When a node joins the cluster, it
gets its Pod. When it leaves, the Pod goes with it. There's no `replicas` field: the number of nodes decides.

Use it for agents that look after the node itself:

- collecting logs (Fluent Bit, Grafana Alloy),
- monitoring the machine (Prometheus node-exporter),
- networking and storage (Cilium, CSI drivers).

```yaml title="daemonset.yaml"
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: log-collector
  namespace: logging
spec:
  selector:
    matchLabels:
      app: log-collector
  updateStrategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 1              # one node at a time
  template:
    metadata:
      labels:
        app: log-collector
    spec:
      tolerations:
        - key: node-role.kubernetes.io/control-plane
          operator: Exists           # run on the control plane too
          effect: NoSchedule
      containers:
        - name: fluent-bit
          image: fluent/fluent-bit:3.2
          resources:
            requests:
              cpu: 50m
              memory: 64Mi
            limits:
              memory: 128Mi
          volumeMounts:
            - name: logs
              mountPath: /var/log
              readOnly: true
      volumes:
        - name: logs
          hostPath:                  # a directory of the node
            path: /var/log
```

## Choose the nodes

- **Tainted nodes** don't get the Pod unless it [tolerates the taint](../../04-scheduler/taint-tolerations.md). That's
  the usual reason for missing logs from GPU or control plane nodes. To run everywhere, use a single toleration with
  `operator: Exists` and no key.
- **Some nodes only:** add a `nodeSelector`, for example to install a GPU driver only where there's a GPU.

```bash
kubectl get daemonset log-collector -n logging           # DESIRED should match READY
kubectl get pods -n logging -l app=log-collector -o wide # which node each Pod runs on
kubectl rollout status daemonset/log-collector -n logging
```

## Keep it small

What a DaemonSet requests is reserved on **every** node. An agent that asks for 200m CPU on 50 nodes takes 10 cores, and
clusters often run five or six agents. With many small nodes, they can eat a good part of what you pay for.

`hostPath` gives the Pod access to the files of the node. Mount only the directory it needs, read-only when possible,
and install agents only from sources you trust.

Draining a node fails if DaemonSet Pods run on it, because they'd come straight back. That's why the command is always
written `kubectl drain NODE --ignore-daemonsets`.
