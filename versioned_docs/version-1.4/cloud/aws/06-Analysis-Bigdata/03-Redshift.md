# Redshift

## Architecture

![Redshift architecture](screenshots/redshift_archi.PNG)

- Performance
  - Massively Parallel Processing (MPP)
  - Columnar storage
  - Column compression (per column; less space and disk I/O)
- Single AZ
- 1 MB block size
- Indexes are materialized but not required
- Data is kept in three places:
  - Original in the cluster
  - Backup in the cluster
  - Backup in S3

- **Durability**

- **Distribution Styles**
  - AUTO
  - EVEN
  - KEY
  - ALL

- **Sort Keys**
  - Single column
  - Compound (default)
  - Interleaved

## Snapshots and DR

- **Multi-AZ** mode available for some clusters
- Snapshots: point-in-time, incremental (only changes saved) cluster backups, stored internally in S3
- Restore into a **new cluster**
- Types:
  - **Manual:** kept until you delete it
  - **Automatic:** e.g. every 8 hours, every 5 GB, or on schedule; retention period configurable
- Manual and automatic snapshots can be copied to another region

## COPY command

- Loads into Redshift from S3, EMR, DynamoDB or remote hosts
- From S3: needs a manifest file and an IAM role

- **UNLOAD command:** exports a table to files in S3

## Redshift Spectrum

- Query data in S3 without loading it into Redshift
