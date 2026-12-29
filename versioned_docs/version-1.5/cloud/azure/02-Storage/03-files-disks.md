# Files, disks, queues and tables

This page covers the storage services that aren't blobs: managed file shares, the disks behind virtual machines, and the two simple services (Queue and Table) that also live in a storage account.

## Azure Files

Fully managed file shares that machines mount like a network drive. Use them to lift and shift applications that expect a file server, to share configuration or content between VMs and containers, or to replace an on-premises file server.

- **Protocols:** SMB 3.x (Windows, Linux, macOS) and NFS 4.1 (Linux, premium shares only). A share uses one protocol.
- **Tiers:** Standard shares on HDD-backed storage; Premium shares on SSD for low latency and high IOPS. Newer provisioned billing models charge for the capacity and performance you provision rather than for transactions.
- **Identity-based access for SMB:** on-premises AD DS, Microsoft Entra Domain Services, or Microsoft Entra Kerberos for hybrid identities. Share-level permissions come from RBAC; file-level permissions are Windows ACLs.
- **Azure File Sync:** keeps an Azure file share synced with Windows Servers. Cloud tiering leaves hot files on the local server and keeps the rest in Azure, which turns a file server into a cache.
- **Protection:** share snapshots, soft delete, and Azure Backup integration.
- **Networking:** SMB uses port 445, which many ISPs and corporate networks block. Reach shares from on-premises over VPN or ExpressRoute with a private endpoint.

## Managed disks

Block storage for Azure VMs. Azure manages the underlying storage; you choose type, size and performance.

| Type | Backing | Best for | Can be an OS disk? |
|---|---|---|---|
| **Ultra Disk** | SSD | The most demanding databases (SAP HANA, top-tier SQL). IOPS and throughput adjustable independently of size | No |
| **Premium SSD v2** | SSD | Production databases and analytics needing high, tunable performance at a lower price than Ultra | No |
| **Premium SSD** | SSD | Production workloads and OS disks for important VMs | Yes |
| **Standard SSD** | SSD | Web servers, light apps, dev/test | Yes |
| **Standard HDD** | HDD | Backups, infrequent access, non-critical workloads | Yes |

- **Disk roles:**
  - **OS disk:** holds the operating system.
  - **Data disks:** your application data; attach several and stripe them for more performance.
  - **Temporary disk:** local to the host, fast, and **not persistent**. Contents are lost on redeploy, resize or host maintenance. Use it for swap or scratch only.
- **Performance** depends on the disk *and* the VM size. A VM has its own IOPS and throughput caps, so a fast disk on a small VM is throttled by the VM.
- **Bursting:** smaller Premium and Standard SSDs can burst above their baseline for short periods.
- **Snapshots** (full or incremental) and **images** for backup and cloning. Azure Backup handles scheduled, application-consistent backups.
- **Shared disks:** one disk attached to several VMs for clustered applications (Windows Server Failover Cluster, Pacemaker). The application must coordinate writes.
- **Redundancy:** LRS by default; ZRS for Premium and Standard SSD so a disk survives a zone failure.
- **Encryption:** server-side encryption is always on (platform or customer-managed keys). **Encryption at host** also encrypts the temp disk and caches. Azure Disk Encryption (BitLocker or dm-crypt inside the guest) is the older approach; Microsoft now steers new deployments to encryption at host.

:::note
Unmanaged disks (VHD files you manage in page blobs in your own storage account) were retired on September 30, 2025. Use managed disks.
:::

See [Virtual machines](../03-Compute/00-virtual-machines.md) for how disks fit into VM sizing.

## Queue Storage

A simple, cheap message queue inside a storage account: messages up to 64 KB, kept up to 7 days by default (configurable), accessed over HTTP. Good for decoupling a web front end from background workers. It has no ordering guarantee, no topics and no dead-letter queue built in. For those, use Service Bus. See [Messaging](../07-Integration/00-messaging.md) for a comparison.

## Table Storage

A schemaless key-value store for structured, non-relational data: each entity has a PartitionKey and a RowKey and up to 252 other properties. Very cheap and fine for simple lookups by key. It has no secondary indexes and limited query options. **Azure Cosmos DB for Table** offers the same API with global distribution, automatic indexing and lower latency. See [Cosmos DB](../05-Databases/01-cosmos-db.md).
