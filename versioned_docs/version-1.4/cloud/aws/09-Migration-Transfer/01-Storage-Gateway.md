# Storage Gateway

Storage Gateway is a VM you run on-premises (VMware, Hyper-V or KVM), or on EC2. It shows local applications the storage protocols they already speak (NFS, SMB, iSCSI) and stores the data in AWS. Use it for hybrid setups: keep apps on-premises, put the bytes in S3, and keep a local cache for speed.

## Gateway types

| Type | Protocol | Where the data lives | Typical use |
|------|----------|----------------------|-------------|
| **S3 File Gateway** | NFS, SMB | Objects in S3 (one file = one object) | File shares backed by S3, feeding on-premises data into a data lake |
| **FSx File Gateway** | SMB | Amazon FSx for Windows File Server | Low-latency local access to an FSx share |
| **Volume Gateway** | iSCSI (block) | S3, exposed as EBS snapshots | Block volumes for on-premises servers, with cloud backup |
| **Tape Gateway** | iSCSI VTL | S3, archived to S3 Glacier / Deep Archive | Replace physical tapes without changing the backup software |

## S3 File Gateway

- Files written to the share show up as S3 objects, so Athena, Glue and EMR can read them directly.
- Recently used data is cached locally. Reads that miss the cache go to S3.
- The gateway reaches the bucket through an IAM role.
- SMB shares can authenticate users with Active Directory.
- You can use any S3 storage class except the Glacier classes. Lifecycle rules can archive objects later.

## Volume Gateway: cached vs stored

- **Cached volumes**: the primary copy is in S3, and only frequently used data stays on local disk. Low on-premises storage, large volumes.
- **Stored volumes**: the primary copy stays on-premises, with asynchronous point-in-time snapshots to S3. Low-latency access to the whole dataset, with the cloud as backup.

Snapshots can be restored as EBS volumes, which is a common way to move a server's disks into AWS.

## Gotchas

- The gateway's local cache disk sets performance. If the cache is too small, every read goes to S3.
- With S3 File Gateway, objects written straight to S3 (not through the gateway) aren't visible on the share until you refresh the cache.
- Storage Gateway is for ongoing hybrid access. For a one-time bulk copy, [DataSync](./05-DataSync.md) is simpler and faster.
