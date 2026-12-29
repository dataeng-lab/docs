---
title: PostgreSQL with CloudNativePG
sidebar_label: CloudNativePG (PostgreSQL)
---

# PostgreSQL with CloudNativePG

A [StatefulSet](../01-basics/controllers/statefulset.md) can start three PostgreSQL Pods, but it knows nothing about
replication, failover or backups. **CloudNativePG** is an [operator](../12-operator/README.md) that does. You ask for a
cluster of three instances, and it:

- creates one **primary** and two **replicas**, and keeps them in sync,
- promotes a replica if the primary fails, and points the applications to it,
- saves every change to object storage, so you can go back to any minute,
- updates PostgreSQL one instance at a time.

![CloudNativePG: applications write through the Service shop-db-rw to the primary and read through shop-db-ro from the replicas. The primary streams its changes to the two replicas, and each instance has its own volume. Backups and the log of changes go to object storage](./img/cloudnativepg.excalidraw.svg)

It manages the Pods and volumes itself, without a StatefulSet, because it needs to control which instance is replaced and
when.

## Install

```bash
helm repo add cnpg https://cloudnative-pg.github.io/charts
helm repo update
helm install cnpg cnpg/cloudnative-pg \
    --namespace cnpg-system --create-namespace \
    --version CHART_VERSION

kubectl get pods -n cnpg-system
```

Also install the `cnpg` command for `kubectl`. You'll use it to see the state of a cluster:

```bash
kubectl krew install cnpg          # or: brew install kubectl-cnpg
```

## Create a cluster

```yaml title="shop-db.yaml"
apiVersion: postgresql.cnpg.io/v1
kind: Cluster
metadata:
  name: shop-db
  namespace: shop
spec:
  instances: 3
  imageName: ghcr.io/cloudnative-pg/postgresql:18.7-standard-trixie

  bootstrap:
    initdb:
      database: shop
      owner: shop

  storage:
    size: 50Gi
    storageClass: gp3
  walStorage:                      # the log of changes, on its own disk
    size: 10Gi
    storageClass: gp3

  resources:
    requests:
      cpu: "1"
      memory: 4Gi
    limits:
      memory: 4Gi

  postgresql:
    parameters:
      shared_buffers: 1GB          # about a quarter of the memory
      max_connections: "200"
    synchronous:                   # wait for one replica before confirming a write
      method: any
      number: 1
      dataDurability: preferred

  affinity:
    podAntiAffinityType: required  # never two instances in the same zone
    topologyKey: topology.kubernetes.io/zone
```

```bash
kubectl apply -f shop-db.yaml
kubectl cnpg status shop-db -n shop
```

The choices that matter:

- **One cluster per application**, in the application's namespace. Upgrades, restores and incidents then affect one team only.
- **Three instances:** during a failure or an update, you still have two.
- **Synchronous replication.** By default, a write is confirmed before the replicas have it, so a failover can lose the last
  changes. With `synchronous`, at least one replica has them too. `preferred` keeps accepting writes if no replica is
  available. `required` stops them instead: choose it when losing data is worse than being down.
- **An exact image version**, so that you decide when PostgreSQL is updated.
- **`podAntiAffinityType: required`** needs a node in three zones. If you don't have that, use
  `topologyKey: kubernetes.io/hostname`.

:::danger
Deleting the `Cluster` object deletes its volumes, and so the data. Protect it: with [Argo CD](../18-argocd/README.md), add
`Prune=false`, and use a StorageClass with `reclaimPolicy: Retain`. Above all, have backups.
:::

## Connect an application

The operator creates three Services, which follow the instances after a failover:

| Service | Goes to | Use it for |
|---|---|---|
| `shop-db-rw` | The primary | Everything by default |
| `shop-db-ro` | The replicas | Reports, heavy reads. The data can be slightly late |
| `shop-db-r` | Any instance | Rarely useful |

It also creates a Secret, `shop-db-app`, with a generated password and a ready-made connection string:

```yaml
spec:
  containers:
    - name: api
      image: my-registry/api:1.4.0
      env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: shop-db-app
              key: uri               # also: username, password, host, port, dbname, jdbc-uri
```

During a failover, connections are cut for a few seconds. The application has to **reconnect and retry**. Check that yours
does, because many connection pools need a setting for it.

To open a session yourself:

```bash
kubectl cnpg psql shop-db -n shop
```

### Databases and roles

You can declare these too. This adds a second database, and a role that can only read it:

```yaml title="database.yaml"
apiVersion: postgresql.cnpg.io/v1
kind: DatabaseRole
metadata:
  name: shop-db-reporting
  namespace: shop
spec:
  cluster:
    name: shop-db
  name: reporting
  login: true
  inRoles: ["pg_read_all_data"]
  password:
    mode: generate                 # in the Secret shop-db-reporting-password
    duration: 2160h                # replaced every 90 days
---
apiVersion: postgresql.cnpg.io/v1
kind: Database
metadata:
  name: shop-db-analytics
  namespace: shop
spec:
  cluster:
    name: shop-db
  name: analytics
  owner: shop
  permissions:
    connect:
      - name: reporting
        type: grant
```

The last lines matter: since version 1.31, only the owner can connect to a new database, unless you allow another role.
The generated password and these permissions also need 1.31. Before that, use `managed.roles` in the `Cluster` and SQL.

When the password is replaced, the old one stops working, so the application has to read the Secret again.

### Too many connections

Each PostgreSQL connection uses several megabytes of memory, and applications with many Pods open a lot of them. A
**Pooler** runs PgBouncer in front of the database, and shares a few connections between many clients:

```yaml title="pooler.yaml"
apiVersion: postgresql.cnpg.io/v1
kind: Pooler
metadata:
  name: shop-db-pooler-rw
  namespace: shop
spec:
  cluster:
    name: shop-db
  instances: 2
  type: rw
  pgbouncer:
    poolMode: transaction
    parameters:
      max_client_conn: "1000"
      default_pool_size: "20"
```

Applications then connect to `shop-db-pooler-rw`. In `transaction` mode, a client can get a different connection for each
transaction, so anything that belongs to a session, such as `SET`, `LISTEN` or session locks, doesn't work. If your
application needs them, use `session`, which saves fewer connections.

## Backups

Replicas aren't a backup: a wrong `DELETE` reaches them immediately. CloudNativePG combines two things in object storage:

- a **base backup**, a full copy of the database, every day for example,
- the **WAL**, the log of every change, sent continuously.

Together, they let you return to any moment since the oldest backup you keep. If the whole cluster is lost, you lose five
minutes of changes at most.

:::warning Many tutorials are out of date
They put `barmanObjectStore` directly in the `Cluster`. This is deprecated, and removed in CloudNativePG 1.32. Use the
**Barman Cloud plugin**, as below, or follow the
[migration guide](https://cloudnative-pg.io/plugin-barman-cloud/docs/migration/).
:::

The plugin goes in the same namespace as the operator, and needs [cert-manager](../13-cert-manager/README.md):

```bash
helm install plugin-barman-cloud cnpg/plugin-barman-cloud \
    --namespace cnpg-system --version CHART_VERSION
```

Say where to store the backups, and when to make them:

```yaml title="backup.yaml"
apiVersion: barmancloud.cnpg.io/v1
kind: ObjectStore
metadata:
  name: shop-db-backups
  namespace: shop
spec:
  retentionPolicy: 30d
  configuration:
    destinationPath: s3://my-postgres-backups/shop
    s3Credentials:
      inheritFromIAMRole: true         # no access keys
    wal:
      compression: gzip
    data:
      compression: gzip
---
apiVersion: postgresql.cnpg.io/v1
kind: ScheduledBackup
metadata:
  name: shop-db-daily
  namespace: shop
spec:
  schedule: "0 0 2 * * *"              # six fields: seconds first
  immediate: true                      # and one right now
  backupOwnerReference: self
  cluster:
    name: shop-db
  method: plugin
  pluginConfiguration:
    name: barman-cloud.cloudnative-pg.io
```

Then add this to the `Cluster`, to send the WAL there and give the Pods their cloud role:

```yaml
spec:
  plugins:
    - name: barman-cloud.cloudnative-pg.io
      isWALArchiver: true
      parameters:
        barmanObjectName: shop-db-backups
  serviceAccountTemplate:
    metadata:
      annotations:
        eks.amazonaws.com/role-arn: arn:aws:iam::ACCOUNT_ID:role/shop-db-backups
```

:::note
The schedule has **six** fields, not five as in a CronJob. With `0 2 * * * *`, you'd get a backup every hour, at two minutes
past.
:::

```bash
kubectl get backups -n shop
kubectl cnpg status shop-db -n shop        # "Continuous Backup status"
```

## Restore

You never restore into the existing cluster. You create a **new** one from the backup, check it, then decide. Here,
someone ran a wrong `DELETE` at 14:32:

```yaml title="shop-db-restored.yaml"
apiVersion: postgresql.cnpg.io/v1
kind: Cluster
metadata:
  name: shop-db-restored
  namespace: shop
spec:
  instances: 1                         # enough to check. Increase it later
  imageName: ghcr.io/cloudnative-pg/postgresql:18.7-standard-trixie
  storage:
    size: 50Gi
    storageClass: gp3
  walStorage:
    size: 10Gi
    storageClass: gp3
  bootstrap:
    recovery:
      source: origin
      database: shop
      owner: shop
      recoveryTarget:
        targetTime: "2026-12-29 14:31:00+01"     # just before. Always give the time zone
  externalClusters:
    - name: origin
      plugin:
        name: barman-cloud.cloudnative-pg.io
        parameters:
          barmanObjectName: shop-db-backups
          serverName: shop-db                    # the original cluster
  serviceAccountTemplate:
    metadata:
      annotations:
        eks.amazonaws.com/role-arn: arn:aws:iam::ACCOUNT_ID:role/shop-db-backups
```

Without `recoveryTarget`, it goes to the latest change saved.

Then choose:

- **Only a table is damaged:** copy it from the restored cluster with `pg_dump`, and keep everything written since.
- **Everything is lost:** point the application to the new cluster, and turn on backups for it. Each cluster writes to a
  folder with its own name, so it won't mix with the old one.

Use the same major version of PostgreSQL as the original. And do this as an exercise before you need it: see
[Test the restore](../25-backup/README.md#test-the-restore).

## Day-to-day operations

**Failover** is automatic. To change the primary yourself, for example before maintenance:

```bash
kubectl cnpg status shop-db -n shop                 # which instance is the primary?
kubectl cnpg promote shop-db shop-db-2 -n shop
```

**A new minor version** (18.6 to 18.7): change `imageName`. The replicas are updated first, then the primary, with a cut of a
few seconds. Do this regularly, for the security fixes.

**A new major version** (17 to 18): also change `imageName`, but the cluster is **completely stopped** during the upgrade.
Make a backup, try it on a restored copy, and measure the time. Afterwards, make a new base backup. If you can't stop for that
long, create a second cluster and copy the changes with logical replication, then switch.

**Grow the disk:** increase `storage.size`, if the [StorageClass](../03-storages/README.md#dynamic-provisioning) allows it.
You can't reduce it.

**Upgrade the operator:** read the release notes first, because some versions restart every cluster. Each release is supported
for only a few months, and for [certain versions of Kubernetes](https://cloudnative-pg.io/documentation/current/supported_releases/).
Check this table before you [upgrade the cluster](../24-upgrades/README.md#prepare).

## Monitor it

Each instance exports metrics on the port `metrics`. With the Prometheus Operator, a `PodMonitor` collects them:

```yaml title="podmonitor.yaml"
apiVersion: monitoring.coreos.com/v1
kind: PodMonitor
metadata:
  name: shop-db
  namespace: shop
spec:
  selector:
    matchLabels:
      cnpg.io/cluster: shop-db
  podMetricsEndpoints:
    - port: metrics
```

| Alert on | Metric |
|---|---|
| No recent backup | `barman_cloud_cloudnative_pg_io_last_available_backup_timestamp` |
| WAL waiting to be sent | `cnpg_collector_pg_wal_archive_status{value="ready"}` |
| A replica that falls behind | `cnpg_pg_replication_lag` |
| Disk usage | The volume metrics of the kubelet |

The second one deserves attention. If the WAL can't be sent, because of a wrong permission on the bucket for example,
PostgreSQL keeps it on the disk. The disk fills up, and the database stops.

## When something goes wrong

```bash
kubectl cnpg status shop-db -n shop --verbose
kubectl describe cluster.postgresql.cnpg.io shop-db -n shop
kubectl cnpg logs cluster shop-db -n shop
kubectl logs deployment/cnpg-cloudnative-pg -n cnpg-system
```

| Problem | Likely cause |
|---|---|
| An instance stays `Pending` | Not enough nodes or zones for the anti-affinity, or [storage](../03-storages/README.md#when-a-volume-doesnt-mount) |
| `Expected empty archive` | A new cluster writes to a folder that already has backups. Set another `serverName` in `plugins` |
| WAL archiving fails | The cloud role, the bucket's name, or the plugin isn't installed |
| The disk is full | WAL that isn't sent, or an unused replication slot. Grow the disk first, then fix the cause |
| `password authentication failed` | The application uses an old copy of the Secret |
| `permission denied for database` | The role doesn't have `CONNECT`, as described above |
| `too many clients already` | Use a Pooler, rather than raising `max_connections` |

## Do you need it?

A **managed database** (RDS, Cloud SQL, Azure Database) is still the simplest choice for the database that your business
depends on. Someone else looks after the disks and the nights.

CloudNativePG is a good fit for many small databases, such as Airflow's, a catalogue's or those of internal tools, for test
environments created on demand, and where no managed service is available. In all cases, test your restores, and make sure
that at least two people on the team know PostgreSQL.
