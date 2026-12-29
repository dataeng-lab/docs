# Transfer Family

Transfer Family runs a managed file-transfer server in front of S3 or EFS. External partners keep using their SFTP client or B2B tools, and the files land in your bucket, where an event can start processing.

## Protocols

| Protocol | Notes |
|----------|-------|
| **SFTP** | The most common. SSH keys or passwords |
| **FTPS** | FTP over TLS. Needs a certificate |
| **FTP** | Unencrypted, so only allowed with a VPC-internal endpoint |
| **AS2** | B2B exchange of signed, encrypted messages (EDI, supply chain) |

## Setup

- **Storage**: S3 bucket or EFS file system. Each user is mapped to a home directory, optionally locked to it (logical directories).
- **Endpoint**: public, or inside your VPC (optionally with Elastic IPs so partners can allow-list fixed addresses).
- **Identity provider**:
  - Service-managed: users and SSH keys stored in Transfer Family
  - AWS Directory Service (Active Directory)
  - Custom: a Lambda function or API Gateway that checks credentials against any backend
- **Managed workflows**: post-upload steps (copy, tag, decrypt, delete, or call Lambda) that run on each file.
- **Web apps**: browser-based access to S3 for users who don't have an SFTP client.

## Gotchas

- You pay per hour for each enabled protocol endpoint, even when idle, plus per GB transferred.
- An IAM role per user (or session policy) controls what they can reach in S3. Scope it to their prefix.
