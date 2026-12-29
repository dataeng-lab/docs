---
title: Kafka with Strimzi
sidebar_label: Strimzi (Kafka)
---

# Kafka with Strimzi

Running Kafka by hand means dozens of settings, certificates to renew, and brokers to restart in the right order.
**Strimzi** is an [operator](../12-operator/README.md) that does this for you. You describe the cluster, the topics and the
users as Kubernetes objects, and it creates and maintains everything else.

This page is about running Kafka on Kubernetes. For Kafka itself, start with
[its concepts](../../../data/05-apache-kafka/01-concepts.md).

![Strimzi: you write Kafka, KafkaNodePool, KafkaTopic and KafkaUser objects. The Cluster Operator creates the controller and broker Pods, their volumes, Services and certificates. The Topic Operator and the User Operator create the topics and users inside Kafka. Applications connect to the bootstrap Service](./img/strimzi.excalidraw.svg)

| Object | Describes |
|---|---|
| `Kafka` | The cluster: version, listeners, settings |
| `KafkaNodePool` | A group of nodes with the same role, size and storage |
| `KafkaTopic` | A topic |
| `KafkaUser` | A user, with its credentials and permissions |
| `KafkaConnect`, `KafkaConnector` | [Kafka Connect](../../../data/05-apache-kafka/06-kafka-connect.md) and its connectors |
| `KafkaMirrorMaker2` | A copy of topics to another cluster |
| `KafkaRebalance` | Moving data between brokers |

:::note
Since version 1.0, Strimzi only accepts `apiVersion: kafka.strimzi.io/v1`. Older tutorials use `v1beta2`, and often
ZooKeeper, which Kafka no longer has.
:::

## Install the operator

```bash
kubectl create namespace strimzi
kubectl create namespace kafka

helm install strimzi-cluster-operator \
    oci://quay.io/strimzi-helm/strimzi-kafka-operator \
    --namespace strimzi \
    --version STRIMZI_VERSION \
    --set 'watchNamespaces={kafka}'

kubectl rollout status deployment/strimzi-cluster-operator -n strimzi
```

Without `watchNamespaces`, the operator only looks at its own namespace. It's the usual reason why nothing happens when you
create a cluster elsewhere.

## Create a cluster

Kafka has two kinds of nodes. **Controllers** hold the metadata and elect leaders. **Brokers** store the messages and serve
the clients. For production, give each its own pool:

```yaml title="kafka.yaml"
apiVersion: kafka.strimzi.io/v1
kind: KafkaNodePool
metadata:
  name: controller
  namespace: kafka
  labels:
    strimzi.io/cluster: platform       # the Kafka object below
spec:
  replicas: 3                          # an odd number, for the vote
  roles: ["controller"]
  storage:
    type: jbod
    volumes:
      - id: 0
        type: persistent-claim
        size: 20Gi
        class: gp3
        kraftMetadata: shared
  resources:
    requests:
      cpu: 500m
      memory: 2Gi
    limits:
      memory: 2Gi
---
apiVersion: kafka.strimzi.io/v1
kind: KafkaNodePool
metadata:
  name: broker
  namespace: kafka
  labels:
    strimzi.io/cluster: platform
spec:
  replicas: 3
  roles: ["broker"]
  storage:
    type: jbod
    volumes:
      - id: 0
        type: persistent-claim
        size: 500Gi
        class: gp3
        kraftMetadata: shared
        deleteClaim: false             # keep the disks if the cluster is deleted
  resources:
    requests:
      cpu: "2"
      memory: 8Gi
    limits:
      memory: 8Gi
  jvmOptions:
    -Xms: 4g
    -Xmx: 4g
---
apiVersion: kafka.strimzi.io/v1
kind: Kafka
metadata:
  name: platform
  namespace: kafka
spec:
  kafka:
    version: 4.4.0
    rack:
      type: topology-label
      topologyKey: topology.kubernetes.io/zone
    listeners:
      - name: tls
        port: 9093
        type: internal
        tls: true
        authentication:
          type: tls                    # clients need a certificate
    authorization:
      type: simple                     # and permission for each topic
    config:
      default.replication.factor: 3
      min.insync.replicas: 2
      offsets.topic.replication.factor: 3
      transaction.state.log.replication.factor: 3
      transaction.state.log.min.isr: 2
      auto.create.topics.enable: "false"
  entityOperator:                      # manages the KafkaTopic and KafkaUser objects
    topicOperator: {}
    userOperator: {}
```

```bash
kubectl apply -f kafka.yaml
kubectl wait kafka/platform --for=condition=Ready --timeout=10m -n kafka
kubectl get pods -n kafka
```

The choices that matter:

- **Three brokers, `replication.factor` 3, `min.insync.replicas` 2.** Each message is on three brokers, and at least two must
  confirm it when the producer uses `acks=all`. You can lose or restart one broker without losing data or stopping.
- **`rack`** puts the copies of a partition in different zones. It only helps if the brokers are in different zones too, so
  [spread them](../04-scheduler/taint-tolerations.md#spread-the-replicas) in the `template` of the pool.
- **Memory:** give the Java heap half or less. Kafka relies on the memory left over to keep recent messages in the disk
  cache.
- **`auto.create.topics.enable: "false"`.** Otherwise, a typo in a topic name creates a new topic instead of an error.
- **No CPU limit.** See [why](../07-resources/README.md#requests-and-limits).

For a test on your laptop, use a single pool with one replica and both roles, set all the replication settings to 1, and
use `ephemeral` storage.

## Topics

```yaml title="topic.yaml"
apiVersion: kafka.strimzi.io/v1
kind: KafkaTopic
metadata:
  name: orders
  namespace: kafka
  labels:
    strimzi.io/cluster: platform
spec:
  partitions: 12
  replicas: 3
  config:
    retention.ms: "604800000"          # 7 days
    min.insync.replicas: "2"
```

Topics are now in Git, with a review for each change. Three things to know:

- **You can add partitions, but not remove them.** Adding some also changes which partition a key goes to, so messages for
  the same customer may no longer be in order during the change. Choose a number with some margin from the start.
- **The number of replicas can't be changed here** either.
- **Deleting the object deletes the topic and its messages.** With [Argo CD](../18-argocd/README.md), protect topics with
  `Prune=false`. To stop managing a topic but keep it, first add the annotation `strimzi.io/managed: "false"`.

If a Kubernetes name can't match the topic name, for example `sales.orders_v1`, set `spec.topicName`.

## Users

Each application gets its own user, with only the rights it needs:

```yaml title="user.yaml"
apiVersion: kafka.strimzi.io/v1
kind: KafkaUser
metadata:
  name: orders-consumer
  namespace: kafka
  labels:
    strimzi.io/cluster: platform
spec:
  authentication:
    type: tls
  authorization:
    type: simple
    acls:
      - resource:
          type: topic
          name: orders
          patternType: literal
        operations: ["Read", "Describe"]
      - resource:
          type: group
          name: orders-consumer
          patternType: literal
        operations: ["Read"]
```

A consumer needs rights on the topic **and** on its consumer group. Forgetting the second one is a common mistake. A producer
needs `Write` and `Describe` on the topic.

The User Operator creates a Secret with the same name, which contains the certificate (`user.crt`) and its key (`user.key`).

## Connect an application

You need three things:

| What | Where |
|---|---|
| Address | The Service `platform-kafka-bootstrap.kafka:9093` |
| Certificate of the cluster, to check that it's the right one | Secret `platform-cluster-ca-cert`, key `ca.crt` |
| Certificate and key of the user | Secret `orders-consumer`, keys `user.crt` and `user.key` |

Mount the two Secrets, for example in `/etc/kafka/ca` and `/etc/kafka/user`:

```python title="consumer.py"
from confluent_kafka import Consumer

consumer = Consumer({
    "bootstrap.servers": "platform-kafka-bootstrap.kafka:9093",
    "security.protocol": "SSL",
    "ssl.ca.location": "/etc/kafka/ca/ca.crt",
    "ssl.certificate.location": "/etc/kafka/user/user.crt",
    "ssl.key.location": "/etc/kafka/user/user.key",
    "group.id": "orders-consumer",
    "auto.offset.reset": "earliest",
})
consumer.subscribe(["orders"])

try:
    while True:
        message = consumer.poll(1.0)
        if message is None:
            continue
        if message.error():
            raise RuntimeError(message.error())
        print(message.key(), message.value())
finally:
    consumer.close()
```

A Pod can only mount Secrets from **its own namespace**, and these are in `kafka`. Copy them where they're needed with a tool
such as External Secrets Operator, rather than by hand: Strimzi renews the certificates, and an old copy stops working when
they expire. The application also has to read the new files, usually by restarting.

### From outside the cluster

Add a second listener. Strimzi creates an address for each broker and
[advertises it](../15-network/service-discovery.md#kafka) to the clients:

```yaml
- name: external
  port: 9094
  type: loadbalancer
  tls: true
  authentication:
    type: tls
```

This creates one load balancer per broker, plus one for the first connection, and you pay for each. Many clouds make them
public by default, so ask for internal ones with annotations.

## Day-to-day operations

**Change a setting or a size.** Edit the object and apply it. Strimzi restarts the brokers one by one, and waits until the
data is replicated before the next. Never delete several broker Pods yourself.

**Grow the disks.** Increase `size` in the pool. The [StorageClass](../03-storages/README.md#dynamic-provisioning) must
allow it, and you can't go back.

**Add brokers.** Increase `replicas`. New brokers stay **empty** until partitions are moved to them. Turn on Cruise Control,
which does this automatically when you add or remove brokers:

```yaml
spec:
  cruiseControl:
    autoRebalance:
      - mode: add-brokers
      - mode: remove-brokers
```

Without it, Strimzi refuses to remove a broker that still holds partitions.

**Maintain the nodes.** Strimzi creates a [disruption budget](../04-scheduler/pod-disruption-budget.md) so that a drain
stops one Pod at a time. The budget only checks that the Pods are ready, not that their data is replicated. Add **Strimzi
Drain Cleaner**, which hands the restart over to the operator, and it does check.

**Stop the operator from acting** during a manual repair:

```bash
kubectl annotate kafka platform strimzi.io/pause-reconciliation="true" -n kafka
```

### Upgrades

There are two versions, and the order matters:

1. **The operator.** Helm doesn't update CRDs, so apply those of the new version yourself, from the
   [release page](https://github.com/strimzi/strimzi-kafka-operator/releases).
2. **Kafka**, by changing `version`. Each Strimzi release supports only a few Kafka versions, so check the
   [table](https://strimzi.io/downloads/) before both steps.

Coming from a version before 1.0? First
[convert your objects](https://strimzi.io/docs/operators/1.0.0/deploying.html#assembly-api-conversion-str) to the `v1` API, and move from ZooKeeper to
KRaft. The operator can't do it afterwards.

## Monitor it

Strimzi can export metrics for Prometheus, and provides example Grafana dashboards. Alert on these first:

| Watch | Why |
|---|---|
| **Consumer lag** | The application is falling behind. It's what users notice first |
| **Under-replicated partitions** | A broker is down or too slow. It should be 0 |
| **Disk usage** | A broker with a full disk stops |
| **Certificate expiry** | Clients that don't reload certificates stop working |

To export the lag, add this to the `Kafka` object. It replaces `kafkaExporter`, deprecated since Strimzi 1.4:

```yaml
spec:
  extraMetrics:
    prometheusEndpoint: {}
    topicRegex: ".*"                   # must match the whole name
    groupRegex: ".*"
```

To add consumers when the lag grows, use [KEDA](../08-scaling/README.md#scale-on-events-with-keda). It reads the lag from
Kafka itself, so on a cluster like this one it needs its own `KafkaUser`.

## When something goes wrong

The status of the object usually has the answer:

```bash
kubectl get kafka,kafkanodepool,kafkatopic,kafkauser -n kafka
kubectl describe kafkatopic orders -n kafka
kubectl logs deployment/strimzi-cluster-operator -n strimzi
kubectl logs deployment/platform-entity-operator -c topic-operator -n kafka
```

| Problem | Likely cause |
|---|---|
| Nothing is created | The operator doesn't watch this namespace, or the label `strimzi.io/cluster` is missing |
| Broker Pods stay `Pending` | Not enough memory, or no [StorageClass](../03-storages/README.md#when-a-volume-doesnt-mount) |
| The topic is `NotReady` | An impossible change, such as fewer partitions |
| `TopicAuthorizationException`, `GroupAuthorizationException` | A right is missing on the topic, or on the group |
| `SSL handshake failed` | Wrong CA certificate, or an old copy |
| It connects from inside, but not from outside | The [advertised addresses](../15-network/service-discovery.md#kafka) |
| `NotEnoughReplicasException` | Fewer than `min.insync.replicas` brokers are available |

## Do you need it?

Strimzi removes most of the routine work, but someone still has to understand Kafka when a broker is slow or a disk fills
up. A **managed service** (Amazon MSK, Confluent Cloud, Event Hubs) costs more per hour, and often less in total for a small
team.

Strimzi makes sense if you already run Kubernetes well, have many topics and teams, need the same platform in several places,
or can't send the data to a provider.

Replication protects against the loss of a broker, not against a deleted topic. For important data, also keep a
[copy elsewhere](../25-backup/README.md#databases): in object storage through Kafka Connect, or in a second cluster through
MirrorMaker 2.
