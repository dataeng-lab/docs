# Block and File Storage

Block storage gives VMs and GKE nodes disks; file storage gives several machines a shared NFS file system. Use Persistent Disk or Hyperdisk for VM boot and data disks, Local SSD for scratch space, and Filestore when many machines need the same files.

## Persistent Disk

Network-attached block storage, independent of the VM's life. Detach it, attach it elsewhere, resize it online.

| Type | Backing | Use it for |
|---|---|---|
| `pd-standard` | HDD | Cheap, sequential workloads, backups |
| `pd-balanced` | SSD | Default for most VMs: boot disks, general apps |
| `pd-ssd` | SSD | Databases and latency-sensitive apps |
| `pd-extreme` | SSD | Highest Persistent Disk IOPS for large databases (older option; Hyperdisk Extreme replaces it) |

- **Zonal** disks live in one zone, like the VM.
- **Regional** disks replicate synchronously to two zones in the region. If a zone fails, you attach the disk to a VM in the other zone. Used for HA databases without application-level replication.
- Performance scales with disk size and the VM's vCPU count.

## Hyperdisk

The newer generation of block storage. You provision capacity, IOPS and throughput **separately** instead of getting performance tied to size.

| Type | Use it for |
|---|---|
| Hyperdisk Balanced | General purpose, boot disks, most databases |
| Hyperdisk Throughput | Big sequential reads and writes: analytics, Hadoop, Kafka |
| Hyperdisk Extreme | The highest IOPS for large databases (SAP HANA, Oracle, SQL Server) |
| Hyperdisk ML | Read-only data shared by many VMs, such as model weights for inference |

Recent machine series (for example C4, N4 and many newer families) support only Hyperdisk, so check compatibility when picking a machine type.

## Local SSD

- Physically attached to the host: very high IOPS and low latency.
- **Ephemeral.** Data survives a reboot but is lost when the VM stops, is deleted, or its host fails.
- Use for caches, scratch space, shuffle data and temporary tables. Never as the only copy of anything.

## Snapshots and images

- **Snapshots** back up a disk. They're incremental (only changed blocks after the first), stored in Cloud Storage, multi-regional by default, and can restore into any zone.
- **Snapshot schedules** take and expire snapshots automatically.
- Create crash-consistent snapshots of a running disk; for application consistency, flush or freeze writes first.
- **Images** are boot disk templates for creating VMs. Use custom images to bake software in ("golden images"), and image families to always get the latest version.
- **Machine images** capture a whole VM: all disks, metadata and configuration.

## Filestore

- Managed **NFS** file shares (NFSv3, and NFSv4.1 on some tiers) for Compute Engine and GKE.
- Tiers range from basic (single zone, lower cost) to zonal and regional (higher performance, regional replication for availability).
- Use it for lift-and-shift apps that expect a shared POSIX file system, content management, shared home directories, or ML training data.
- On GKE, mount it through the Filestore CSI driver. See [GKE](../03-Compute/01-gke.md).

**Google Cloud NetApp Volumes** is the alternative when you need SMB shares, NetApp features (snapshots, clones, replication) or very large file systems.

## Which one?

| | Cloud Storage | Persistent Disk | Hyperdisk | Local SSD | Filestore |
|---|---|---|---|---|---|
| Type | Object | Block | Block | Block | File (NFS) |
| Access | HTTP API from anywhere | One VM (read-write) | One or more VMs, depending on type | One VM | Many VMs |
| Durability | Very high | High, zonal or regional | High | Ephemeral | High |
| Performance | High throughput | Scales with size | Provisioned separately | Highest | High |
| Typical use | Data lake, backups, exports | Boot and data disks | Databases, analytics nodes | Scratch, caches | Shared files |

See [Cloud Storage](./00-cloud-storage.md) for object storage and [Compute Engine](../03-Compute/00-compute-engine.md) for the VMs these disks attach to.
