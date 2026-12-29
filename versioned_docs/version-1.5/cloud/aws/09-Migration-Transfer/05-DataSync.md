# DataSync

DataSync is a managed copy service for moving large amounts of files or objects over the network. Use it for migrations and for recurring syncs, for example copying a nightly export from an on-premises NAS into S3.

## How it works

- **Agent**: a VM you deploy near the source, needed for on-premises and other-cloud sources. AWS-to-AWS transfers (e.g. S3 to EFS) need no agent.
- **Locations**: source and destination.
  - On-premises and other clouds: NFS, SMB, HDFS, self-managed object storage, Azure Blob, Google Cloud Storage
  - AWS: S3 (any storage class), EFS, all FSx file systems
- **Task**: a source, a destination and options. Each run is a task execution.

## What it handles for you

- Incremental copies: later runs only transfer what changed.
- Integrity checks during and after transfer.
- Preserves metadata such as permissions and timestamps where the target supports it.
- Include/exclude filters, scheduling, and bandwidth limits so it doesn't saturate a shared link.
- Encryption in transit (TLS). Can run over Direct Connect or a VPC endpoint to stay off the public internet.

## DataSync or something else?

| Need | Use |
|------|-----|
| One-time or scheduled bulk copy over the network | **DataSync** |
| On-premises apps keep reading and writing, with data stored in AWS | [Storage Gateway](./01-Storage-Gateway.md) |
| Partners send or receive files over SFTP/FTPS/AS2 | [Transfer Family](./06-Transfer-Family.md) |
| Not enough bandwidth for the volume | Bigger link or Direct Connect. The [Snow devices](./00-Snow-Family.md) are being retired |
| Database tables, not files | [DMS](./02-Database-Migration-Service.md) |
