# Storage Gateway

- Hybrid cloud storage: connects on-premises resources to the cloud
- Works for a one-time migration or a long-term hybrid setup
- Types
  - **S3 File Gateway**
    - Access S3 buckets over **NFS** and **SMB**
    - Caches most recently used data
    - Bucket access through an IAM role per File Gateway
    - SMB integrates with Active Directory (AD) for user authentication
  - **FSx File Gateway**
    - Native access to Amazon FSx for Windows File Server
    - Local cache for frequently accessed data
  - **Volume Gateway**
    - Block storage over **iSCSI**, backed by S3
    - Two types
      - Cached volumes
      - Stored volumes
  - **Tape Gateway**
    - For companies whose backup processes use physical tapes
