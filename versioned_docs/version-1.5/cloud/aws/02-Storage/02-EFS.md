# EFS (Elastic File System)

EFS is a managed NFS file system that many Linux machines can mount at the same time. It grows and shrinks with the data, so you never provision capacity. Use it when several instances, containers or Lambda functions need to share the same files.

## Basics

- Protocol: **NFSv4.0 and 4.1**. Linux only. For Windows, use [FSx for Windows File Server](./03-FSx.md).
- Clients: EC2, ECS, EKS, Lambda, and on-premises servers over Direct Connect or VPN.
- **Mount targets**: one per AZ, each with an IP address in a subnet. Their **security groups** must allow NFS (TCP 2049) from the clients.
- **Regional** file systems store data across several AZs. **One Zone** file systems store it in a single AZ: cheaper, but not resilient to losing that AZ.
- Pay per GB actually stored. EFS costs more per GB than EBS or S3, so lifecycle policies matter.

## Storage classes and lifecycle

- **Standard**: frequently accessed files, low latency.
- **Infrequent Access (IA)**: cheaper storage, with a fee per GB read.
- **Archive**: cheapest, for files read a few times a year.
- **Lifecycle policies** move files to IA or Archive after N days without access, and can move them back to Standard on the next access.

## Throughput and performance modes

| Throughput mode | How it works | Use it for |
|---|---|---|
| Elastic (default) | Scales up and down with the workload; you pay for what you use | Spiky or unpredictable workloads |
| Provisioned | You set the throughput, whatever the amount of data stored | Steady, high throughput with little data |
| Bursting | Throughput grows with storage size and uses burst credits | Legacy. Elastic is usually the better choice |

- **Performance modes**: *General Purpose* (default, lowest latency) and *Max I/O* (legacy, higher latency). Use General Purpose unless you have a measured reason not to.

## Security

- Network: mount targets and their security groups.
- Access: IAM policies on the file system, plus POSIX permissions.
- **Access points**: an entry point that forces a specific POSIX user and group and a root directory. They give each application its own isolated slice of a shared file system.
- Encryption at rest with KMS (chosen at creation). TLS in transit through the EFS mount helper (`mount -t efs -o tls`).

## EFS vs EBS vs S3

| | EFS | EBS | S3 |
|---|---|---|---|
| Type | File (NFS) | Block | Object (HTTP API) |
| Access | Many clients at once | One instance (Multi-Attach aside) | Any client, from anywhere |
| Scope | Region (or one AZ) | One AZ | Region |
| Capacity | Grows automatically | Provisioned size | Unlimited |
| Use it for | Shared files, home directories, CMS content | Boot disks, databases | Data lakes, backups, static content |
