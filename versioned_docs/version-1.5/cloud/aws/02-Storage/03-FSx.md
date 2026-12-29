# FSx

FSx gives you fully managed third-party file systems. Choose it when EFS doesn't fit: you need SMB and Active Directory, HPC-level throughput, or NetApp and ZFS features.

## The four flavours

| Flavour | Protocols | Use it for |
|---|---|---|
| FSx for Lustre | Lustre (Linux client) | HPC, ML training, large-scale data processing. Sub-millisecond latency and very high throughput |
| FSx for Windows File Server | SMB | Windows file shares, integrated with Active Directory (ACLs, DFS, shadow copies) |
| FSx for NetApp ONTAP | NFS, SMB, iSCSI, NVMe/TCP | Migrating NetApp workloads. Snapshots, clones, deduplication, compression, SnapMirror replication |
| FSx for OpenZFS | NFS | Migrating ZFS or Linux file servers. Snapshots and clones, low latency |

## FSx for Lustre

- Can be linked to an **S3 bucket** (data repository association): files show up in the file system and load from S3 on first access, and results can be written back to S3. This is the usual setup for processing data lake files with HPC or ML jobs.
- Deployment types:
  - **Scratch**: temporary storage for short-lived processing. Data isn't replicated, so a failed server means lost files. Cheapest option with the best burst performance.
  - **Persistent**: long-term storage. Data is replicated within one AZ, and failed file servers are replaced automatically within minutes.

## FSx for Windows File Server

- Joins your Active Directory (AWS Managed Microsoft AD or your own on-premises AD).
- Single-AZ or Multi-AZ (a standby in another AZ with automatic failover).
- Reachable from on-premises over VPN or Direct Connect. Daily backups go to S3.

## Choosing quickly

- Linux clients sharing files, no special requirements: [EFS](./02-EFS.md).
- Windows or SMB clients: FSx for Windows File Server.
- Compute jobs that need very high throughput on S3 data: FSx for Lustre.
- You already run NetApp, or need several protocols on the same data: FSx for NetApp ONTAP.
