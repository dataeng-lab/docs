# Aurora

- Amazon's proprietary database engine, MySQL and PostgreSQL compatible
- *5x* the performance of MySQL, *3x* that of PostgreSQL
- Up to **15 replicas**, with faster replication than MySQL

## Basics

- Starts at **10 GB** and grows in **10 GB increments** up to **128 TB** (storage auto-scaling)
- Compute scales up to **96 vCPUs** and **768 GB** of memory
- 2 copies of data per AZ, across at least 3 AZs (6 copies)
- Backups only for **35 days**

## Advanced

- Replica auto-scaling: adds reader replicas
- **Custom Endpoints:** define a subset of Aurora instances as a custom endpoint; the reader endpoint is then generally not used
- Serverless
  - Automated database that auto-scales on actual usage
  - Good for infrequent, intermittent or unpredictable workloads
  - No capacity planning
  - Pay per second; can be more cost-effective
- Aurora Multi-Master
  - In case you can't continuously write availability for the writer nodes
  - Every node does R/W, instead of promoting a read replica to new master
- Global Aurora
  - **Aurora Cross-Region Read Replicas**
    - Useful for disaster recovery
    - Simple to set up
  - **Aurora Global Database (Recommended)**
    - 1 primary region (read/write)
    - Up to 5 secondary (read-only) regions, replication lag under 1 second
    - Up to 16 read replicas per secondary region
    - Promoting another region (disaster recovery) has an RTO of `< 1 minute`
    - Typical cross-region replication takes under 1 second

- Reader endpoint
- **Aurora Parallel Query:** pushes down and spreads a single query's compute across thousands of CPUs in Aurora's storage layer
