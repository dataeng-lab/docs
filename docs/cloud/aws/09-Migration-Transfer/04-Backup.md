# AWS Backup

AWS Backup sets one backup policy and applies it across many AWS services, instead of configuring snapshots service by service. Use it when you need consistent retention, cross-account copies, or proof for auditors that backups exist.

## Building blocks

- **Backup plan**: when to back up (schedule or continuous), how long to keep it, and when to move it to cold storage.
- **Resource assignment**: which resources a plan covers, picked by tag or by ARN. Tag-based assignment means new resources are protected automatically.
- **Backup vault**: where recovery points are stored, encrypted with a KMS key.
- **Recovery point**: one backup of one resource.

## Supported services

Among others: EC2 and EBS, RDS and Aurora, DynamoDB, EFS, FSx, S3, DocumentDB, Neptune, Redshift, Storage Gateway volumes, and VMware VMs on-premises. Some services support **continuous backup** with point-in-time restore (RDS, Aurora, S3).

## Protection and compliance

- **Vault Lock** makes a vault write-once-read-many (WORM):
  - *Governance mode*: users with special permissions can still change or remove the lock.
  - *Compliance mode*: once the grace period ends, nobody can delete recovery points before retention expires, not even the root user.
- **Cross-Region and cross-account copies**: keep a copy outside the blast radius of a compromised account or a Regional outage.
- **Backup policies in AWS Organizations**: apply backup plans to every account from the management account.
- **Backup Audit Manager**: checks backups against controls (frequency, retention, encryption) and produces reports.
- **Restore testing**: restores recovery points on a schedule to prove they actually work.

## Gotchas

- A backup you've never restored is a guess. Use restore testing.
- Cold storage has a minimum stay (90 days) and not every resource type supports it.
- AWS Backup doesn't replace Multi-AZ or replicas. Those protect availability, and backups protect against deletion and corruption.
