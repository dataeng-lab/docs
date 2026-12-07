---
title: Network Security
---

# Network Security

Identity is the main perimeter in zero trust, but network controls still matter: they limit what an attacker
with stolen credentials can reach, and they block exfiltration.

## Design principles for data platforms

- **No public endpoints for data stores.** Databases, warehouses, Kafka, and object storage should be reachable
  only from private networks or through private endpoints.
- **Segment by environment and sensitivity**: separate VPCs/VNets or subnets for dev, staging, and prod, and for
  restricted workloads (for example, the PCI cardholder environment).
- **Private connectivity to managed services**: AWS PrivateLink / VPC endpoints, Azure Private Endpoints, GCP
  Private Service Connect / Private Google Access. Traffic to S3, Snowflake, or Databricks then stays off the
  internet.
- **Control egress**, not only ingress. Data exfiltration is outbound traffic. Route outbound traffic through a
  NAT/firewall or proxy with an allowlist, and use **VPC Service Controls** (GCP) or **endpoint policies**
  (AWS) so that data can only be copied to *your* buckets.
- **Encrypt everything in transit**, including internal east-west traffic (TLS/mTLS).

## Controls

| Control | Layer | Example |
|---|---|---|
| Security groups / NSGs | Instance/NIC, stateful | Kafka brokers accept 9093 only from the producer subnet |
| Network ACLs / firewall rules | Subnet | Deny all inbound from the internet to data subnets |
| Kubernetes NetworkPolicies | Pod | Only the `airflow-worker` pods can reach the Postgres metadata DB |
| Private endpoints + endpoint policies | Service | S3 gateway endpoint that only allows `lake-prod-*` buckets |
| IP allowlists / network policies in SaaS | Service | Snowflake network policy, Databricks IP access lists |
| WAF | HTTP | Protect data APIs and BI portals from common web attacks |
| Bastion / session manager | Admin access | AWS SSM Session Manager, Azure Bastion, IAP. No public SSH |

## Protocols for moving data

### SSH

Encrypted remote shell and tunnelling (port 22).

- Use **key-based authentication** (Ed25519) and disable password login and root login (`PasswordAuthentication no`,
  `PermitRootLogin no`).
- Prefer short-lived **SSH certificates** (Vault SSH, Teleport) or cloud session managers over distributing
  static keys.
- SSH tunnels (`ssh -L 5432:db.internal:5432 bastion`) are handy for debugging, but are not a substitute for
  private connectivity in production pipelines.

### File transfer: FTP, FTPS, SFTP

| Protocol | Security | Recommendation |
|---|---|---|
| **FTP** (21) | Credentials and data in clear text | **Never use** |
| **FTPS** | FTP over TLS. Firewall-unfriendly (separate data channels) | Acceptable when a partner requires it |
| **SFTP** (22) | Runs over SSH. One encrypted channel, key-based auth | **Default choice** for partner file exchange |

For partner exchanges, managed services (AWS Transfer Family, Azure Blob SFTP, GCS with a gateway) can land files
directly in object storage. Use one account per partner, restrict each to its own directory, verify file
checksums, and scan uploads for malware before processing.

### Other

- **HTTPS** for APIs and webhooks. Verify certificates.
- **JDBC/ODBC** with TLS and certificate verification (see [TLS & PKI](../03-cryptography/02-tls-pki.md)).
- **VPN / Direct Connect / ExpressRoute / Interconnect** for hybrid connectivity between on-premises sources and
  the cloud.

## Example: lock an S3 bucket to a VPC endpoint

```json
{
  "Sid": "DenyAccessOutsideVpce",
  "Effect": "Deny",
  "Principal": "*",
  "Action": "s3:*",
  "Resource": ["arn:aws:s3:::lake-prod-restricted", "arn:aws:s3:::lake-prod-restricted/*"],
  "Condition": {
    "StringNotEquals": { "aws:SourceVpce": "vpce-0abc123def4567890" }
  }
}
```

Even with valid credentials, requests from outside the VPC endpoint (for example from a laptop at home) are
denied. Keep a documented exception path for administrators so that you do not lock yourself out.
