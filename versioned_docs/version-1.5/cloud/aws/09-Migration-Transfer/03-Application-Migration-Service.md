# Application Migration Service (MGN)

MGN is AWS's tool for **rehost** ("lift-and-shift") migrations. It copies whole servers, physical, virtual or from another cloud, to EC2 without changing the application or the OS.

## How it works

1. Install the **replication agent** on each source server.
2. The agent replicates disks at block level, continuously, to a **staging area** in your account. The staging area uses cheap instances and EBS volumes.
3. Launch **test instances** to check the app works on AWS. The source keeps running and replicating.
4. On cutover day, stop writes on the source, let replication catch up, and launch the **cutover instances**. Downtime is usually minutes.
5. Finalize the cutover, which removes the staging resources for that server.

- Launch templates control the instance type, subnet, security groups and so on for the converted servers.
- Post-launch actions can run scripts, install the SSM agent, or apply other changes after launch.

## Related

- **AWS Server Migration Service (SMS)** is discontinued. MGN replaced it.
- **AWS Elastic Disaster Recovery (DRS)** uses the same replication technology for disaster recovery: it keeps a standby copy of servers in AWS and launches it when the primary site fails.
- For databases, use [DMS](./02-Database-Migration-Service.md) instead of copying the database server's disks when you want to move to RDS or Aurora.
