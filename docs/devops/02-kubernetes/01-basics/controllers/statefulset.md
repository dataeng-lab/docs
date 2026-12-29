---
sidebar_position: 5
title: StatefulSet
---

# StatefulSet

The Pods of a Deployment are interchangeable. Those of a database aren't: each one holds different data, and the others
need to know who is who. A **StatefulSet** gives each Pod:

- **a stable name:** `es-0`, `es-1`, `es-2`, instead of a random suffix,
- **its own volume**, which follows it when it moves to another node,
- **an order:** `es-0` starts first. Pods are updated and removed in the opposite order.

It suits databases, Kafka, Elasticsearch and other systems that replicate their own data.

## Example

It needs a **headless Service**, which gives each Pod a DNS name such as `es-0.es.dev.svc.cluster.local`:

```yaml title="statefulset.yaml"
apiVersion: v1
kind: Service
metadata:
  name: es
  namespace: dev
spec:
  clusterIP: None            # headless: DNS returns the Pods, not a virtual address
  selector:
    app: es
  ports:
    - name: http
      port: 9200
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: es
  namespace: dev
spec:
  serviceName: es            # the Service above
  replicas: 3
  selector:
    matchLabels:
      app: es
  template:
    metadata:
      labels:
        app: es
    spec:
      containers:
        - name: elasticsearch
          image: docker.elastic.co/elasticsearch/elasticsearch:8.17.0
          ports:
            - name: http
              containerPort: 9200
          volumeMounts:
            - name: data
              mountPath: /usr/share/elasticsearch/data
  volumeClaimTemplates:      # one PersistentVolumeClaim per Pod: data-es-0, data-es-1...
    - metadata:
        name: data
      spec:
        accessModes: ["ReadWriteOnce"]
        resources:
          requests:
            storage: 10Gi
```

This shows the structure, not a complete Elasticsearch setup.

## What surprises people

**It doesn't replicate your data.** Kubernetes gives you three Pods and three empty disks. Copying data between them is
the job of the application.

**Volumes stay when Pods go.** Scaling down or deleting the StatefulSet keeps the claims, so that you don't lose data by
accident. You also keep paying for them. To delete them automatically, on a test cluster for example:

```yaml
spec:
  persistentVolumeClaimRetentionPolicy:
    whenDeleted: Delete      # when the StatefulSet is deleted
    whenScaled: Retain       # when it's scaled down
```

**The volume size can't be changed in the StatefulSet.** Resize each claim, if the
[StorageClass](../../03-storages/README.md#dynamic-provisioning) allows it. Then replace the StatefulSet without
touching its Pods:

```bash
kubectl patch pvc data-es-0 -n dev -p '{"spec":{"resources":{"requests":{"storage":"20Gi"}}}}'
kubectl delete statefulset es -n dev --cascade=orphan      # the Pods keep running
kubectl apply -f statefulset.yaml                          # with the new size
```

**A Pod on a dead node isn't replaced right away.** Kubernetes can't tell whether the node is off or only unreachable,
and two copies of `es-0` writing to the same data would corrupt it. Delete the Pod with `--force` only once you're
sure that the machine is off.

**One stuck Pod blocks the others.** By default, `es-1` waits for `es-0` to be ready. If the members have to find each
other before they become ready, set `podManagementPolicy: Parallel`.

## Before you run a database this way

| Option | You look after |
|---|---|
| Managed service (RDS, Cloud SQL, MSK) | Settings and cost |
| [Operator](../../12-operator/README.md) ([CloudNativePG](../../27-cloudnativepg/README.md), [Strimzi](../../26-strimzi/README.md)) | The operator, storage, restore tests |
| Your own StatefulSet | Everything: replication, failover, backups, upgrades |

For production, take one of the first two. Writing your own is a good exercise, and fine for a development database that
you can afford to lose.
