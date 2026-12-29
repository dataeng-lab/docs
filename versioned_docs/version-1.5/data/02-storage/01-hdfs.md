---
title: HDFS
---

# HDFS (Hadoop Distributed File System)

**HDFS** is the distributed file system of the Hadoop ecosystem. It stores very large files across a cluster
of ordinary machines and keeps several copies of every piece, so that losing a disk or a whole server doesn't
lose data.

HDFS is designed for a specific workload: **write once, read many times**, with large sequential reads.
It is excellent at scanning terabytes of log files. It is poor at storing millions of tiny files or
updating a file in place.

:::note
In the cloud, object storage (Amazon S3, Azure Data Lake Storage, Google Cloud Storage) has largely replaced
HDFS for new data platforms. The concepts below still matter: they explain how distributed storage works, and
HDFS remains common on-premises.
:::

## Architecture

HDFS follows a leader/worker design with two kinds of nodes.

| | NameNode | DataNode |
|---|---|---|
| **Role** | Manages the file system **metadata** | Stores the actual **data blocks** |
| **Knows** | The directory tree, file permissions, and which blocks make up each file and where they are | Only the blocks on its own disks |
| **Operations** | Open, close, rename and delete files and directories | Read and write blocks; create, delete and replicate them on the NameNode's instructions |
| **How many** | One active (plus standbys for high availability) | Many, from a few to thousands |

When a client reads a file, it asks the NameNode *where* the blocks are, then reads the data **directly from
the DataNodes**. The NameNode never sits in the data path, which is why one NameNode can serve a large cluster.

## Blocks

HDFS splits every file into large **blocks**, **128 MB** by default (`dfs.blocksize`). A 1 GB file becomes 8
blocks, which can be stored on 8 different machines and processed in parallel.

Why blocks?

- **Files can be larger than any single disk**, because their blocks are spread across the cluster.
- **Storage is simple to manage**: the system deals with fixed-size units, so it's easy to compute capacity.
- **Metadata is separated from data**: the NameNode tracks blocks, the DataNodes store them.
- **Replication works per block**, which makes recovery from failures fast and fine-grained.

### Replication

Each block is copied to several DataNodes, **3 by default** (`dfs.replication`). The default placement is
**rack-aware**:

1. the first replica on the writer's node (or a random node),
2. the second on a node in a **different rack**,
3. the third on another node in that same second rack.

This survives the loss of a whole rack while limiting traffic between racks.

When reading, HDFS uses the **closest replica**: on the same node if possible, then the same rack, then the
local data center. This saves bandwidth and reduces latency.

### Re-replication

The NameNode constantly checks that every block has enough replicas. It schedules new copies when:

- a DataNode stops sending heartbeats (it is considered dead),
- a replica is found to be corrupted,
- a disk fails,
- the replication factor of a file is increased.

### Checksums and data integrity

Disks silently corrupt data over time ("bit rot"). HDFS protects against it with **checksums**:

- when data is written, DataNodes verify the checksum before storing the block,
- when data is read, the client verifies the checksum and reads another replica if it doesn't match,
- a background **block scanner** on each DataNode periodically re-checks all stored blocks.

### Erasure coding

Since Hadoop 3, HDFS also supports **erasure coding** (similar to RAID). Instead of storing three full copies
(200% overhead), it stores data plus parity blocks, for about 50% overhead with similar fault tolerance. It
costs more CPU and is mainly used for cold data.

## How the NameNode keeps its metadata

The NameNode keeps the whole namespace **in memory** for speed. To survive restarts, it persists it in two
files:

- **FsImage**: a full snapshot of the namespace (the directory tree, file properties, and the mapping of
  files to blocks).
- **EditLog**: a journal of every change since the last FsImage (a file created, deleted, renamed, its
  replication changed).

On startup, the NameNode loads the FsImage and replays the EditLog. If the EditLog grows huge, startup takes
a long time, so the two are regularly merged into a new FsImage. This is a **checkpoint**. It happens:

- every `dfs.namenode.checkpoint.period` seconds (1 hour by default), or
- after `dfs.namenode.checkpoint.txns` transactions (1 million by default), whichever comes first.

Checkpoints are done by the **Standby NameNode** in a high-availability setup, or by the **Secondary
NameNode** in a simple one. Despite its name, the Secondary NameNode is *not* a backup: it only builds
checkpoints.

:::note Where are the block locations?
Block locations are not stored in the FsImage. DataNodes report the blocks they hold when they start and
periodically after that (**block reports**), and the NameNode rebuilds the mapping in memory.
:::

### Safe mode

When the NameNode starts, it enters **safe mode**, a read-only state:

1. DataNodes send their block reports.
2. A block is considered safe once enough of its replicas have been reported.
3. When a configurable percentage of blocks is safe (`dfs.namenode.safemode.threshold-pct`, 99.9% by
   default), the NameNode leaves safe mode.
4. It then re-replicates any block that is still under-replicated.

You can check or control it manually with `hdfs dfsadmin -safemode get|enter|leave`.

## High availability

In a basic setup, the NameNode is a **single point of failure**: if it goes down, the whole file system is
unavailable. High availability (HA) fixes this:

- Two or more NameNodes run: one **active**, the others **standby**.
- The active NameNode writes every EditLog entry to a group of **JournalNodes** (at least 3, always an odd
  number so a majority can be reached).
- Standby NameNodes read from the JournalNodes and stay in sync, ready to take over.
- With automatic failover, a **ZKFailoverController** on each NameNode uses ZooKeeper to detect failures and
  elect the new active NameNode.

Hadoop 3 supports more than two NameNodes. Three is a common choice. Going beyond five is not recommended,
because of the communication overhead.

The setup prevents **split brain**, where two NameNodes both believe they are active and write conflicting
changes: the JournalNodes accept writes from only one NameNode at a time (fencing).

## Federation

A single NameNode is limited by its memory: every file, directory and block takes about 150 bytes of heap.
**Federation** scales the namespace horizontally:

- several **independent** NameNodes each manage part of the namespace (for example, `/user` and `/data`),
- they don't coordinate with each other,
- all DataNodes store blocks for all NameNodes.

## Other features

- **Trash**: deleted files are first moved to `/user/<username>/.Trash` and permanently removed after
  `fs.trash.interval` minutes (set in `core-site.xml`, 0 disables the trash). Deleting with
  `hdfs dfs -rm -skipTrash` bypasses it.
- **Centralized caching**: frequently read files can be pinned in DataNode memory with **cache directives**,
  grouped into **cache pools** that control permissions and limits.
- **Snapshots**: read-only, point-in-time copies of a directory, useful for backups and recovering from
  mistakes.

## Common problems

- **Too many small files.** Each file costs NameNode memory regardless of its size, so millions of small files
  overload the NameNode and slow down every job (one task per file). Compact small files into larger ones
  (ideally close to the block size).
- **No in-place updates.** HDFS files can be appended to, but not modified. Updating data means rewriting
  files. Table formats like [Apache Iceberg](../06-apache-iceberg/01-architecture.md) work around this by
  writing new files and tracking changes in metadata.
- **NameNode as a bottleneck.** A NameNode with too little memory or too many requests slows the whole
  cluster. Use HA, federation, and keep the file count under control.
