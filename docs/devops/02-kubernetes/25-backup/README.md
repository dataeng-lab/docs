---
title: Backup and Restore
---

# Backup and Disaster Recovery

Kubernetes replaces failed Pods and nodes by itself. It doesn't protect you from a deleted namespace, a corrupted database
or the loss of the whole cluster. Replicas don't help either: they copy the mistake within seconds.

Start with two questions for each application, and ask the business rather than guess:

- **How much data can we lose?** This is the **RPO**. One day means one backup a day.
- **How long can we be down?** This is the **RTO**. It decides how automated the restore must be.

## What to back up

| What | Where it lives | How to save it |
|---|---|---|
| **Your manifests** | Git | Already done, if everything is in Git |
| **Data** | Volumes, databases | Database backups, volume snapshots |
| **Secrets** | A secrets manager, or the cluster | Back up the secrets manager. Copy the others with Velero |
| **The state of the cluster** | etcd | Velero, or etcd snapshots on your own control plane |
| **Images** | A registry | Keep the versions you use. Don't depend on a public registry |

### Isn't Git enough?

With [Argo CD](../18-argocd/README.md), Git can recreate most of a cluster in an hour. But some things are never in Git:

- the **data** in the volumes,
- **Secrets** created by hand, and the private key of tools such as Sealed Secrets. Without that key, the encrypted
  Secrets in your repository are useless,
- **objects created by operators or by hand** that nobody documented,
- **the order:** CRDs before the objects that use them, storage before databases,
- **what's outside:** DNS records, IAM roles, networks. [Terraform](../../01-terraform/01-introduction.md) should cover
  these.

The only way to know what's missing is to rebuild a cluster from scratch, once, as a test.

## Velero

**Velero** saves Kubernetes objects to object storage, together with the data of their volumes. Use it to bring back a
namespace deleted by mistake, or to copy an application to another cluster. It works on managed clusters, where you don't
have access to etcd.

### Install

You need a bucket, in another region or another account if possible. This example is for AWS, with a service account linked
to an IAM role rather than access keys:

```bash
velero install \
    --provider aws \
    --plugins velero/velero-plugin-for-aws:PLUGIN_VERSION \
    --bucket my-velero-backups \
    --backup-location-config region=eu-west-1 \
    --features=EnableCSI \
    --use-node-agent \
    --use-volume-snapshots=false \
    --no-secret

velero backup-location get          # must say Available
```

The plugin's version depends on Velero's: its
[README](https://github.com/velero-io/velero-plugin-for-aws#compatibility) has the table.

### Volumes: snapshot or copy?

| Method | How | Good to know |
|---|---|---|
| **CSI snapshot** | The storage system takes a snapshot | Fast, but it stays with the same provider, often in the same region |
| **CSI snapshot, then copy** (`snapshotMoveData`) | The snapshot is copied to the bucket, then deleted | Survives the loss of the region or account. Slower |
| **File copy** (`defaultVolumesToFsBackup`) | An agent on each node reads the files | Works without snapshots, on NFS for example. Files can change during the copy |

The second is the safest default. The first two need a [CSI driver](../03-storages/README.md#snapshots) that supports
snapshots, and a `VolumeSnapshotClass` with the label `velero.io/csi-volumesnapshot-class: "true"`.

### Schedule backups

```yaml title="schedule.yaml"
apiVersion: velero.io/v1
kind: Schedule
metadata:
  name: daily-production
  namespace: velero
spec:
  schedule: "0 2 * * *"              # UTC
  template:
    includedNamespaces:
      - shop
      - airflow
    snapshotMoveData: true
    ttl: 720h                        # deleted after 30 days
```

Before a risky operation, make one by hand:

```bash
velero backup create before-upgrade --include-namespaces shop --snapshot-move-data --wait
velero backup describe before-upgrade --details
velero backup logs before-upgrade
```

`PartiallyFailed` means that something is missing. Treat it as a failure, and alert on it, as well as on the absence of a
recent backup.

### Restore

To check a backup or recover one file, restore into **another namespace**, next to the original:

```bash
velero restore create shop-test --from-backup before-upgrade \
    --namespace-mappings shop:shop-restore
velero restore describe shop-test --details
kubectl get pods,pvc -n shop-restore
```

- By default, Velero **doesn't change what already exists**. To go back to an earlier state, delete the broken objects
  first.
- Restored applications **start working** right away. A copy of a consumer reads real messages, and a copy of a CronJob
  sends real emails. Check what will run before you restore next to production.
- If Argo CD manages the namespace, pause its automatic sync during the restore, or both will work against each other.

## Databases

A snapshot catches the disk in the middle of its work, as if the power had been cut. Most databases recover from that, but
you can only go back to the moment of the snapshot.

The database's own tools do better. They continuously save the log of changes, so you can return to **any minute**, for
example just before a wrong `DELETE`:

- with a **managed database**, turn on point-in-time recovery and check how many days it keeps,
- with an operator such as [CloudNativePG](../27-cloudnativepg/README.md#backups), configure backups to object storage.
  They include this log,
- for a small database, a daily `pg_dump` in a [CronJob](../01-basics/controllers/job.md) is simple, and easy to restore
  elsewhere.

For a data platform, look at each part separately:

| Part | Need |
|---|---|
| Tables in object storage | No Kubernetes backup. Turn on versioning in the bucket, or use the snapshots of [Iceberg](../../../data/06-apache-iceberg/05-time-travel-and-branching.md) |
| Table catalogue | **Yes.** Without it, the files are there but nobody knows which ones belong to which table |
| Airflow database | Yes: run history, connections, variables |
| Kafka | Usually replication, plus a copy of important topics to object storage |
| Spark | Nothing: jobs can run again |

## etcd snapshots

On a managed cluster, the provider takes care of etcd, and you can skip this part. On your own control plane, etcd holds
every object in the cluster. A snapshot is the quickest way to bring back the **same** cluster.

On a kubeadm cluster, etcd runs as a Pod that contains the tools:

```bash
ETCD=etcd-NODE_NAME
PKI=/etc/kubernetes/pki/etcd

kubectl exec -n kube-system $ETCD -- etcdctl \
    --endpoints=https://127.0.0.1:2379 \
    --cacert=$PKI/ca.crt --cert=$PKI/server.crt --key=$PKI/server.key \
    snapshot save /var/lib/etcd/snapshot.db

kubectl exec -n kube-system $ETCD -- etcdutl snapshot status /var/lib/etcd/snapshot.db -w table
```

The file is now in `/var/lib/etcd` on that node. Copy it to storage outside the cluster, then delete it from the node. Do
the same with `/etc/kubernetes/pki`, which holds the certificates of the cluster, and with the encryption configuration if
you encrypt Secrets.

:::danger
A snapshot contains **every Secret** of the cluster, and `pki` contains the keys that control it. Encrypt both, and restrict
who can read them.
:::

### Restore etcd

This replaces the whole state of the cluster: everything created since the snapshot is forgotten. For one deleted
namespace, use Velero instead.

These steps are for a **single** control plane node. With several, follow the
[official guide](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/#restoring-an-etcd-cluster),
because every member has to be restored from the same snapshot. You need `etcdutl` on the node, from the
[etcd releases](https://github.com/etcd-io/etcd/releases), in the same minor version as your cluster.

```bash
# 1. Stop the control plane: the kubelet stops what's no longer in this directory
sudo mkdir -p /etc/kubernetes/manifests-stopped
sudo sh -c 'mv /etc/kubernetes/manifests/*.yaml /etc/kubernetes/manifests-stopped/'
sudo crictl ps                       # wait until etcd and kube-apiserver are gone

# 2. Restore into a new directory
sudo etcdutl snapshot restore snapshot.db \
    --data-dir /var/lib/etcd-restored \
    --bump-revision 1000000000 --mark-compacted

# 3. Swap the directories, and keep the old one
sudo mv /var/lib/etcd /var/lib/etcd-old
sudo mv /var/lib/etcd-restored /var/lib/etcd

# 4. Start again
sudo sh -c 'mv /etc/kubernetes/manifests-stopped/*.yaml /etc/kubernetes/manifests/'
sudo systemctl restart kubelet
```

The two options in step 2 tell controllers that the history has changed. Without them, some keep working with objects that no
longer exist.

Then compare the cluster with reality. Pods created after the snapshot are still running but unknown to the cluster, and
cloud disks may exist without a matching volume.

## Test the restore

A backup that has never been restored is only a hope. Every few months, on a test cluster:

1. Create an empty cluster with [Terraform](../../01-terraform/01-introduction.md).
2. Deploy the platform from Git.
3. Restore the data.
4. Check it: count the rows, open the application, run a pipeline.
5. Measure the time, and compare it with the RTO you promised.
6. Fix the instructions where you got stuck.

Let someone other than the author follow the instructions. During a real incident, the author may be on holiday.

### Checklist

- [ ] Backups are outside the cluster, in another account or region.
- [ ] Nobody can delete them with the cluster's own credentials. Turn on object lock in the bucket.
- [ ] They're encrypted, and the key isn't stored only in the cluster.
- [ ] Someone is alerted when a backup fails, or doesn't run.
- [ ] The retention matches your needs and your legal obligations, including the
  [deletion of personal data](../../../security/04-data-protection/04-privacy-compliance.md).
- [ ] The last restore test was less than six months ago.
