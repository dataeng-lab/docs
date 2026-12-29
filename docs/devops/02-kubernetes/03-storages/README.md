---
title: Storage
---

# Storage

A container's file system disappears when the container restarts. **Volumes** hold what should last longer. They
belong to the Pod, and all its containers can mount them.

| Type | Lives as long as | Use it for |
|---|---|---|
| `emptyDir` | The Pod | Temporary files, a cache, sharing files between containers |
| `configMap`, `secret` | The object | Configuration files |
| `hostPath` | The node | Agents that read node files. Avoid it elsewhere: it ties the Pod to a node and weakens security |
| `persistentVolumeClaim` | The claim, beyond the Pod | Databases, anything you want to keep |

```yaml
spec:
  containers:
    - name: app
      image: my-registry/app:1.4.0
      volumeMounts:
        - name: scratch
          mountPath: /tmp/work
        - name: data
          mountPath: /var/lib/app
  volumes:
    - name: scratch
      emptyDir:
        sizeLimit: 2Gi
    - name: data
      persistentVolumeClaim:
        claimName: app-data
```

## Persistent storage

Three objects separate what an application needs from how it's provided:

- **PersistentVolumeClaim (PVC):** a request. "I need 10 GiB, mounted read-write by one node."
- **PersistentVolume (PV):** a real piece of storage, such as a cloud disk.
- **StorageClass:** how to create PVs on demand: which driver, what type of disk, encrypted or not.

![Dynamic provisioning: the Pod mounts a PersistentVolumeClaim. The claim names a StorageClass, whose CSI driver creates a disk at the cloud provider and a PersistentVolume that represents it. Kubernetes then binds the claim to the volume](./img/dynamic-provisioning.excalidraw.svg)

### Dynamic provisioning

This is the normal case. You create a claim, and the StorageClass creates the disk:

```yaml title="pvc.yaml"
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: app-data
spec:
  accessModes:
    - ReadWriteOnce
  storageClassName: gp3
  resources:
    requests:
      storage: 10Gi
```

```yaml title="storageclass.yaml"
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: gp3
provisioner: ebs.csi.aws.com
parameters:
  type: gp3
  encrypted: "true"
reclaimPolicy: Delete
allowVolumeExpansion: true
volumeBindingMode: WaitForFirstConsumer
```

- **`reclaimPolicy`** says what happens to the disk when the claim is deleted. `Delete` removes the data too. Use
  `Retain` for data you can't recreate.
- **`WaitForFirstConsumer`** creates the disk only once the Pod is scheduled, so they end up in the same zone.
- **`allowVolumeExpansion`** lets you increase the size later by editing the claim. It can't be reduced.

`gp3` and `ebs.csi.aws.com` are for AWS. The driver has to be installed in the cluster, and needs permission to create
disks. Managed clusters offer it as an add-on.

If a claim has no `storageClassName`, the cluster's default class is used. See `kubectl get storageclass`.

### Static provisioning

An administrator creates the PV, and the claim binds to it. It's useful for storage that already exists:

```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: demo-pv
spec:
  capacity:
    storage: 1Gi
  accessModes:
    - ReadWriteOnce
  storageClassName: manual
  hostPath:                    # for a local test cluster only
    path: /tmp/demo-pv
    type: DirectoryOrCreate
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: demo-pvc
spec:
  accessModes:
    - ReadWriteOnce
  storageClassName: manual
  volumeName: demo-pv
  resources:
    requests:
      storage: 1Gi
```

## Access modes

| Mode | Who can mount it | Typical storage |
|---|---|---|
| `ReadWriteOnce` | One node, read-write | Cloud disks (EBS, Persistent Disk, Azure Disk) |
| `ReadWriteOncePod` | One Pod, read-write | Cloud disks, when you need a strict guarantee |
| `ReadOnlyMany` | Many nodes, read-only | Shared reference data |
| `ReadWriteMany` | Many nodes, read-write | Network file systems (EFS, Filestore, Azure Files) |

`ReadWriteOnce` means one **node**, not one Pod: two Pods on the same node can both write. Asking for `ReadWriteMany` on a
cloud disk doesn't work, and the claim stays `Pending`.

## Snapshots

A **VolumeSnapshot** copies a volume at a point in time. It needs a CSI driver that supports it, and the snapshot
controller:

```yaml title="snapshot.yaml"
apiVersion: snapshot.storage.k8s.io/v1
kind: VolumeSnapshot
metadata:
  name: app-data-before-upgrade
spec:
  volumeSnapshotClassName: ebs-snapshots
  source:
    persistentVolumeClaimName: app-data
```

To restore it, create a new claim that starts from the snapshot:

```yaml title="restored-pvc.yaml"
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: app-data-restored
spec:
  accessModes: ["ReadWriteOnce"]
  storageClassName: gp3
  dataSource:
    apiGroup: snapshot.storage.k8s.io
    kind: VolumeSnapshot
    name: app-data-before-upgrade
  resources:
    requests:
      storage: 10Gi            # at least the original size
```

The snapshot contains what was on the disk at that moment, as after a power cut. Most databases recover from that, but
their own backup tool is safer. See [Backup and restore](../25-backup/README.md).

## When a volume doesn't mount

```bash
kubectl get pvc -n dev                       # Bound, or Pending?
kubectl describe pvc app-data -n dev         # events
kubectl describe pod POD -n dev
```

| What you see | Likely cause |
|---|---|
| Claim `Pending`, `waiting for first consumer` | Normal: no Pod uses it yet |
| Claim `Pending`, with a provisioning error | Wrong StorageClass name, driver missing or without permission |
| `Multi-Attach error` | The disk is still attached to another node. Wait a few minutes, or use the `Recreate` [strategy](../01-basics/controllers/deployment.md#strategies) |
| `volume node affinity conflict` | The disk is in another zone than the nodes with room |
| `Permission denied` in the application | Set [`fsGroup`](../10-security/README.md#security-context) |
| Claim stuck in `Terminating` | A Pod still uses it. This protects your data |

## For data platforms

- Keep large datasets in **object storage** (S3, GCS, ADLS), not in Kubernetes volumes. Compute can then come and
  go freely.
- Give Spark executors fast local disks for shuffle data, through `emptyDir` or local volumes.
- Disk speed often depends on its size or on settings that you pay for. If a database is slow, check the limits of the
  disk before adding CPU.
- A PVC isn't a backup. Take snapshots or database dumps, keep them outside the cluster, and test restoring them.
