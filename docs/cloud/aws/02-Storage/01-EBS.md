# EBS (Elastic Block Store)

EBS gives EC2 instances network-attached block storage: a virtual disk that keeps its data when the instance stops. Use it for boot volumes, databases you run yourself and anything else that needs a file system on one instance.

## Basics

- A volume lives in **one AZ** and can only attach to instances in that AZ. To move it, take a snapshot and create a new volume elsewhere.
- Usually one volume attaches to one instance at a time (see [Multi-Attach](#multi-attach)). An instance can have many volumes.
- You can change size, type and performance while the volume is in use (Elastic Volumes). You can grow a volume but never shrink it. Extend the file system afterwards.
- Volumes are replicated inside their AZ, which protects against hardware failure but not against losing the AZ.
- **Delete on termination** is on by default for the root volume and off for additional volumes.

## Volume types

| Type | Family | Performance | Use it for |
|---|---|---|---|
| gp3 | General purpose SSD | 3,000 IOPS and 125 MiB/s baseline whatever the size. Buy more IOPS and throughput separately | Default choice: boot volumes, most apps |
| gp2 | General purpose SSD (older) | 3 IOPS per GB with burst credits, so performance is tied to size | Legacy. Move to gp3, which is cheaper and more predictable |
| io2 Block Express | Provisioned IOPS SSD | Highest IOPS and throughput, sub-millisecond latency, 99.999 % durability | Critical databases (Oracle, SQL Server, SAP HANA) |
| io1 | Provisioned IOPS SSD (older) | Provisioned IOPS, lower limits than io2 | Legacy. Prefer io2 |
| st1 | Throughput optimized HDD | Throughput-oriented, sequential reads and writes | Big data, data warehouses, log processing |
| sc1 | Cold HDD | Lowest cost, low throughput | Rarely accessed sequential data |
| standard | Magnetic (previous generation) | Low | Legacy only |

- **Boot volumes** can be gp2, gp3, io1, io2 or standard. HDD types (st1, sc1) can't be boot volumes.
- Current instance types are **EBS-optimized** by default: EBS traffic gets dedicated bandwidth, separate from other network traffic. The instance type also caps EBS bandwidth, so a fast volume can't go faster than its instance allows.

## Encryption

- Uses KMS keys (the AWS-managed `aws/ebs` key or your own customer-managed key).
- Encrypts data at rest, data moving between the instance and the volume, and every snapshot made from the volume.
- No noticeable performance impact.
- Off by default, but you can turn on **encryption by default** per Region in the EC2 settings. Do it.
- An unencrypted volume can't be encrypted in place. Take a snapshot, copy it with encryption on, and create a new volume from the copy.

## Snapshots

- Point-in-time backups stored in S3, managed by AWS (you don't see them in your buckets).
- **Incremental**: only blocks changed since the previous snapshot are stored. Deleting a snapshot never breaks the others.
- You can take a snapshot while the volume is attached. For a consistent copy, flush the application or stop the instance first.
- You can copy snapshots to other Regions and share them with other accounts (sharing an encrypted snapshot also requires sharing its KMS key).
- **Fast Snapshot Restore (FSR)**: volumes created from the snapshot deliver full performance immediately, without the usual warm-up while blocks load from S3. Billed per hour per AZ.
- **Snapshot Archive tier**: up to 75 % cheaper for snapshots you keep for 90 days or more. Restoring takes 24–72 hours.
- **Recycle Bin**: keeps deleted snapshots (and AMIs) for a retention period you set, so an accidental delete can be undone.
- **Data Lifecycle Manager (DLM)**: creates, copies and deletes snapshots on a schedule, based on tags. AWS Backup does the same across many services.

## Multi-Attach

- Attach one **io1 or io2** volume to up to 16 Nitro instances in the **same AZ**. Each instance gets full read and write access.
- The application has to coordinate writes. Standard file systems such as ext4 and XFS will corrupt data. Use a cluster-aware file system or an application that manages concurrent access.

## EBS vs instance store

| | EBS | Instance store |
|---|---|---|
| Location | Network-attached | Physical disk on the host |
| Persistence | Survives stop/start | Lost on stop, hibernate, termination or host failure |
| Performance | Up to io2 Block Express limits | Very high IOPS, lowest latency |
| Use it for | Anything you want to keep | Caches, buffers, scratch space, data replicated elsewhere |
