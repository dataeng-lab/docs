# Choosing a migration approach

Every workload in a migration gets one of the "7 Rs". The choice decides which tool you use.

## The 7 Rs

| Strategy | Meaning | Example |
|----------|---------|---------|
| **Retire** | Turn it off. Nobody needs it | Old reporting server with no users |
| **Retain** | Leave it where it is for now | App with a hard on-premises dependency |
| **Rehost** | Lift-and-shift to EC2, no changes | Copy VMs with MGN |
| **Relocate** | Move the hypervisor platform as-is | VMware workloads moved to a VMware-based environment on AWS |
| **Repurchase** | Replace with a SaaS product | Self-hosted CRM to a SaaS CRM |
| **Replatform** | Small changes to use managed services | Self-managed MySQL to RDS |
| **Refactor** | Re-architect for cloud-native services | Monolith to containers or serverless |

Rehost is the fastest way to empty a data center. Replatform and refactor cost more up front but cut running costs and operational work later.

## Which tool for what

| You're moving | Tool |
|---------------|------|
| Whole servers (rehost) | [Application Migration Service](./03-Application-Migration-Service.md) |
| Databases, or ongoing CDC | [Database Migration Service](./02-Database-Migration-Service.md) |
| Files and objects over the network | [DataSync](./05-DataSync.md) |
| Ongoing hybrid file/block/tape access | [Storage Gateway](./01-Storage-Gateway.md) |
| Partner file exchange (SFTP/FTPS/AS2) | [Transfer Family](./06-Transfer-Family.md) |
| Backups and their retention | [AWS Backup](./04-Backup.md) |
