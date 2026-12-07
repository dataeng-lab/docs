# Relational Database Service (RDS)

- [Storage Auto Scaling](#storage-auto-scaling)
- [Multi-AZ](#multi-az)
- [Read replicas](#read-replicas)
- [RDS Custom](#rds-custom)
- [Encryption](#encryption)
- [Backups](#backups)
- [RDS \& Aurora Security](#rds--aurora-security)
- [Scaling](#scaling)
- [RDS Proxy](#rds-proxy)

## Storage Auto Scaling

- Grows the RDS instance's storage automatically when free space runs low
- You must set a Maximum Storage Threshold (upper limit for DB storage)
- Storage is modified automatically if:
  - Free storage is under 10 %
  - Low storage lasts at least 5 minutes
  - 6 hours have passed since the last modification

## Multi-AZ

- Exact copy of your database in another AZ, for disaster recovery
- On failure, RDS fails over to the standby automatically

## Read replicas

- Read-only copies of the primary database
- Boost performance for read-heavy workloads by taking load off the primary
- **Within AZ**, **cross-AZ** or **cross-region**
- Can be promoted to standalone databases
- Require automatic backups
- **Up to 5 replicas** per database
- Each replica has its own DNS endpoint
- Asynchronous replication

## RDS Custom

- Oracle and SQL Server only
- Full access to the underlying OS
- Turn off automation mode before working on the OS, and take a snapshot first

## Encryption

- At-rest encryption available for all RDS engines
- Also encrypts automated backups, snapshots and read replicas

## Backups

- Automated backups
  - Retention: **1 to 35 days**
  - Store transaction logs throughout the day
  - Enabled by default
  - All data stored in S3
  - No extra charge for backup storage
  - Storage I/O may be suspended during backup
- Manual snapshots
  - Taken by the user
  - Persist even after the original RDS instance is deleted

## RDS & Aurora Security

- **At-rest encryption**
  - Master and replica encryption with AWS KMS must be set at launch
  - Unencrypted master means unencrypted read replicas
  - To encrypt an unencrypted database: take a DB snapshot and restore it as encrypted
- **In-flight encryption**
  - TLS-ready by default; use the AWS TLS root certificate on the client
- **IAM Authentication**
  - Connect with IAM roles instead of username/password
- **Security Groups**
  - Control network access to RDS / Aurora
- No SSH, except on RDS Custom
- Audit logs can be sent to CloudWatch Logs for longer retention

## Scaling

- Vertical scaling
- Scaling storage
- Read replicas
- Aurora serverless

## RDS Proxy

- Middleman between your app and RDS
- Handles all network traffic, including opening, maintaining and closing connections
- Needs fewer connections, so less DB load
- Simplifies application logic
- Enforces IAM authentication for the DB and stores credentials securely in AWS Secrets Manager
- Works with PostgreSQL, MySQL or Aurora
- Serverless, autoscaling, highly available (multi-AZ)
