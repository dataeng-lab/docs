---
title: Internals
---

# Kafka Internals

This page explains what happens inside a Kafka cluster: how metadata is managed, how partitions are
replicated, how requests are handled and how data is stored on disk. Knowing this helps you choose settings
and debug problems.

## Cluster metadata and the KRaft controller

A cluster needs to know which brokers are alive, which topics exist, where each partition's replicas live and
which replica leads. This is the **cluster metadata**.

Since Kafka 4.0, metadata is managed with **KRaft** (Kafka Raft):

- A small group of nodes (usually 3) runs as **controllers**. They elect an **active controller** using the
  Raft consensus protocol.
- All metadata changes (new topic, new leader, ACL change...) are written to an internal, replicated log
  called `__cluster_metadata`.
- Brokers follow this log and keep an up-to-date copy of the metadata in memory.

The active controller is responsible for administrative decisions: assigning partitions to brokers, detecting
broker failures and **electing new partition leaders**.

A node's role is set with `process.roles`: `controller`, `broker`, or both (only for small or test setups).
Each node has a unique `node.id`.

:::note History
Before KRaft, this metadata lived in Apache ZooKeeper, and one broker acted as the controller by creating an
ephemeral `/controller` node there. Running a separate ZooKeeper cluster added operational work and limited
how many partitions a cluster could handle. KRaft became production-ready in Kafka 3.3, and Kafka 4.0 removed
ZooKeeper mode.
:::

## Replication

Each partition has a **replication factor**, usually 3: the number of copies kept on different brokers.

- The **leader replica** handles all writes, and by default all reads.
- **Follower replicas** fetch records from the leader to stay up to date. If the leader fails, one of them
  takes over.

Kafka places replicas on different brokers, and on different racks if you set `broker.rack`, so that one
machine or rack failure doesn't lose data.

### In-sync replicas (ISR)

A follower is **in sync** if it has caught up with the leader recently. If it falls behind for longer than
`replica.lag.time.max.ms` (30 s by default), the leader removes it from the **ISR** (in-sync replica set).

The ISR matters for two reasons:

1. With `acks=all`, a write is acknowledged once **every replica in the ISR** has it.
2. Normally, only an in-sync replica can become the new leader, so no acknowledged data is lost.

### `min.insync.replicas`

If the ISR shrinks to just the leader, `acks=all` would mean "acknowledged by one broker", which is no safer
than `acks=1`. `min.insync.replicas` (set per topic or per broker) prevents this: if the ISR is smaller than
this value, the leader **rejects** writes with `acks=all` (`NotEnoughReplicasException`).

The classic setup is **replication factor 3 with `min.insync.replicas=2`**: you can lose one broker and keep
writing safely.

### Unclean leader election

What if every in-sync replica is down and only an out-of-sync follower remains?

- `unclean.leader.election.enable=false` (default): the partition stays **unavailable** until an in-sync
  replica comes back. No data is lost, but you can't read or write.
- `true`: the out-of-sync replica becomes leader. The partition is available again, but **records that only
  existed on the old leader are lost**.

It's a choice between availability and consistency. For payments or orders, keep it disabled. For metrics or
logs, where losing a few records is acceptable, enabling it can make sense.

### Preferred leader

The **preferred leader** is the first replica in the partition's replica list, which is usually the leader
when the topic was created. Kafka spreads preferred leaders evenly across brokers.

After a broker restarts, its partitions are led by other brokers, and the load becomes unbalanced. With
`auto.leader.rebalance.enable=true` (default), Kafka periodically moves leadership back to the preferred
leader, as long as it is in sync.

## Broker identity

Every broker has a unique ID (`node.id`). If a broker dies and you replace it with a new machine using the
**same ID**, it takes back the same partition replicas and catches up automatically.

## Request processing

Clients talk to brokers using a binary protocol over TCP. The main request types:

### Metadata request

A client asks any broker for the topics it is interested in. The broker answers with each topic's partitions,
their replicas and their current leaders. The client caches this (refreshed every `metadata.max.age.ms`, 5
minutes by default, or sooner after a "not leader" error) and then sends produce and fetch requests directly
to the right leaders.

### Produce request

When the leader receives a batch, it:

1. checks that the client is **authorized** to write to the topic,
2. checks that `acks` is valid (`0`, `1` or `all`),
3. with `acks=all`, checks that there are enough in-sync replicas (`min.insync.replicas`),
4. appends the batch to the partition log,
5. replies immediately (`acks=1`), or waits until all in-sync replicas have fetched the records
   (`acks=all`).

### Fetch request

Consumers, and followers, ask for records starting at a given offset. Both sides can set limits:

- `fetch.min.bytes` and `fetch.max.wait.ms`: wait until there is enough data, to avoid many tiny responses.
  This saves CPU and network.
- `max.partition.fetch.bytes` and `fetch.max.bytes`: maximum data per partition and per response, so a
  consumer doesn't run out of memory.

Consumers can only read records that have been replicated to all in-sync replicas (up to the **high
watermark**). Otherwise a consumer could read a record that is later lost in a leader failure.

Brokers send log data using **zero-copy** (`sendfile`): bytes go straight from the operating system's page
cache to the network socket, without being copied into the application. This is a large part of Kafka's
speed, and it works because the on-disk format is the same as the network format.

## Physical storage

### Partitions on disk

The unit of storage is a **partition replica**. Each one is a directory under one of the paths in `log.dirs`.
A partition can't be split across disks, so a single partition can never be larger than one disk.

With several disks you can use RAID, or list each disk in `log.dirs` (JBOD) and let Kafka spread partitions
across them.

### Segments

A partition is not one huge file. It is split into **segments** (1 GB or 7 days by default,
`log.segment.bytes` / `log.roll.ms`). Only the latest, **active** segment receives writes. Retention works on
whole segments: when an old segment is fully past `retention.ms` or `retention.bytes`, it is deleted.

```text
/var/kafka-logs/orders-0/
  00000000000000000000.log        ← records
  00000000000000000000.index      ← offset → byte position
  00000000000000000000.timeindex  ← timestamp → offset
  00000000000000052841.log        ← active segment (named after its first offset)
  ...
```

### Record format

Records are stored in **batches**, exactly as the producer sent them, including compression. Each batch holds
the offsets, timestamps, keys, values and headers, a **magic byte** giving the format version, and the
compression codec. Because brokers don't decompress or re-encode batches, they can use zero-copy.

To inspect a segment:

```bash
kafka-dump-log.sh --files /var/kafka-logs/orders-0/00000000000000000000.log --print-data-log
```

### Indexes

Each segment has two index files:

- the **offset index** maps an offset to its byte position in the `.log` file,
- the **time index** maps a timestamp to an offset, which is used when a consumer seeks by time.

The indexes are sparse (one entry every few KB), so they are small enough to stay in memory. Finding an
offset is a binary search in the index, then a short scan in the log.

## Log compaction

With `cleanup.policy=compact`, a background cleaner rewrites old segments and keeps **only the latest record
for each key**.

```text
Before:  k1=A  k2=B  k1=C  k3=D  k2=E
After:   k1=C  k3=D  k2=E
```

- The active segment is never compacted. Compaction only runs on older segments.
- A record with a key and a **null value** is a **tombstone**: it marks the key as deleted. After
  `delete.retention.ms`, the tombstone itself is removed too.
- Records **without a key** can't be compacted. Producing them to a compacted topic fails.
- Offsets are kept. Compaction leaves gaps in the offsets but never renumbers records.

Compacted topics are used for the "latest value per key", such as Kafka Connect's offset topic,
`__consumer_offsets`, or the changelog topics behind [Kafka Streams](./05-kafka-streams.md) state stores.
