# Storage account

A storage account is the container for Azure's core storage services: Blob (including Data Lake Storage Gen2), Files, Queue and Table. You pick the performance type, the redundancy and the network and security settings once at the account level, and every service inside inherits them. Most data platforms on Azure start with one.

## Basics

- The name is globally unique: 3 to 24 characters, lowercase letters and digits only.
- Each service gets its own endpoint:
  - `https://<account>.blob.core.windows.net`
  - `https://<account>.dfs.core.windows.net` (Data Lake Storage Gen2)
  - `https://<account>.file.core.windows.net`
  - `https://<account>.queue.core.windows.net`
  - `https://<account>.table.core.windows.net`
- An account lives in one region and one resource group. Billing covers capacity, transactions, data retrieval (cool, cold and archive tiers) and data transfer out of the region.
- Each account has scalability targets (requests per second, ingress, egress). Very hot workloads sometimes spread data across several accounts.

## Account types

| Type | Services | Use it for |
|---|---|---|
| **Standard general-purpose v2** | Blob, Data Lake, Files, Queue, Table | Almost everything. The default choice |
| **Premium block blobs** | Block and append blobs on SSD | Low-latency blob workloads, small transactions, analytics with many small files |
| **Premium file shares** | Azure Files on SSD | High-performance SMB or NFS shares |
| **Premium page blobs** | Page blobs only | Niche: unmanaged VM disks and other page blob workloads |

General-purpose v1 and the old BlobStorage accounts are legacy. Upgrade them to v2.

## Redundancy

Azure always keeps several copies of your data. The redundancy option decides where those copies live.

| Option | Copies | Survives | Notes |
|---|---|---|---|
| **LRS** (locally redundant) | 3 in one datacenter | Disk or rack failure | Cheapest. Lost if the datacenter is lost |
| **ZRS** (zone redundant) | 3 across availability zones in the region | Loss of one zone | Good default for production in regions with zones |
| **GRS** (geo-redundant) | LRS in the primary region + LRS in the paired region | Loss of the whole primary region | Secondary is replicated asynchronously |
| **GZRS** (geo-zone-redundant) | ZRS in the primary + LRS in the paired region | Zone loss and region loss | Highest durability |
| **RA-GRS / RA-GZRS** | Same as GRS / GZRS | Same | Adds read access to the secondary endpoint (`<account>-secondary...`) |

- Geo-replication is asynchronous. The **recovery point objective (RPO)** is the data you could lose: the writes made to the primary that hadn't reached the secondary yet. Microsoft says this lag is typically under 15 minutes, but there's no SLA on it.
- Without RA-, the secondary is only usable after a failover. **Customer-managed failover** lets you promote the secondary yourself. After failover the account is LRS in the new primary until you reconfigure geo-redundancy.
- Premium accounts support LRS and ZRS only.

## Authorizing access

| Method | How it works | Recommendation |
|---|---|---|
| **Microsoft Entra ID + RBAC** | Users, groups, service principals and managed identities get data roles such as Storage Blob Data Reader or Contributor | Preferred. No secrets to manage, auditable. See [RBAC](../01-Identity-Security/01-rbac.md) |
| **Shared Key** (account keys) | Two keys per account, each gives full access to everything | Avoid. Rotate them, store them in [Key Vault](../01-Identity-Security/02-key-vault.md), or disable Shared Key authorization entirely |
| **User delegation SAS** | A signed URL scoped to a container or blob, signed with Entra credentials | Best kind of SAS: limited, short-lived, revocable by revoking the delegation key |
| **Service SAS / account SAS** | Signed with an account key | Use a **stored access policy** so you can revoke them; keep expiry short |
| **Anonymous access** | Public read on a container | Off by default; leave it off unless you're serving public content |

- RBAC roles split into **management plane** (Owner, Contributor: manage the account, which can include reading keys) and **data plane** (Storage Blob Data Reader, Storage Blob Data Contributor, Storage Queue Data Contributor, and so on: read and write the data itself).
- For Data Lake Storage Gen2, POSIX-style ACLs add folder- and file-level permissions on top of RBAC. See [Data Lake Storage Gen2](./02-data-lake-gen2.md).

## Encryption

- **At rest:** Storage Service Encryption, AES-256, always on and can't be turned off. Keys are Microsoft-managed by default, or customer-managed keys stored in Key Vault or Managed HSM. **Infrastructure encryption** adds a second layer at the hardware level for compliance needs.
- **In transit:** "Secure transfer required" (HTTPS only) is on by default. Set the minimum TLS version to 1.2.
- **Client-side encryption** is available in the SDKs if the service must never see plaintext.

## Networking

- **Public endpoint with firewall:** allow selected virtual networks and IP ranges, deny the rest.
- **Service endpoints:** traffic from a subnet reaches the account over the Azure backbone, but the account keeps its public IP.
- **Private endpoints:** the account gets a private IP in your VNet (one per service: blob, dfs, file, ...) and you can disable public access. Needs private DNS zones. Preferred for production. See [Virtual network](../04-Network/00-vnet.md).
- "Allow trusted Microsoft services" lets services such as Azure Backup or Event Grid through the firewall.

## Protection and monitoring

- **Microsoft Defender for Storage** detects unusual access, malware uploads and sensitive data exposure. See [Defender and Sentinel](../01-Identity-Security/03-defender-sentinel.md).
- **Resource locks** stop someone deleting the account by mistake.
- **Monitoring:** metrics in Azure Monitor; send resource logs (every read, write and delete) to Log Analytics, Event Hubs or another storage account through diagnostic settings. The older "Storage Analytics" logging is classic; use diagnostic settings instead.

## Gotchas

- Changing redundancy is not always instant: some conversions (for example LRS to ZRS) need a conversion request or a migration.
- A hierarchical namespace (Data Lake Gen2) is enabled per account, and the upgrade is one-way.
- Account keys bypass RBAC and ACLs. Anyone with a key has everything.
