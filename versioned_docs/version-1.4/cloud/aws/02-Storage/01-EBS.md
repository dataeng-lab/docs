# EBS (Elastic Block Store)

- Storage volumes you attach to EC2 instances
- Encryption
  - **Disabled** by default; can be enabled for all EBS volumes in EC2 settings
  - Encrypts data ***at-rest*** and ***in-transit***
  - Snapshots of an encrypted volume are **always** encrypted
  - Instances created from an encrypted AMI are encrypted too
  - No impact on instance performance

- **EBS-Optimization**
  - Separates the storage path from the network path

- Types
  - Solid State Drives (SSD)
    - **General Purpose SSD (gp2):** boot disks and general apps
    - **General Purpose SSD (gp3):** high performance apps
    - **Provisioned IOPS (io1):** OLTP and latency-sensitive apps
    - **Provisioned IOPS (io2):** same as io1, with more IOPS
  - Hard Disk Drives (HDD)
    - **Throughput Optimized HDD:** big data, warehouse and ETL
    - **Cold HDD (sc1):** infrequently accessed data and low cost apps

- Boot volumes for EC2 can only be: gp2, gp3, io1, io2 and Magnetic (Standard)
- **EBS Multi-Attach**: attach one volume to multiple EC2 instances in the **same AZ**, each with full read/write
  - Only on Provisioned IOPS io2 or io1 volumes

## Volumes and Snapshot

- **Volumes**
  - Where the data lives
  - Always in the same AZ as the EC2 instance
  - Size and volume type can be changed on the fly
- **Snapshot**
  - State of the volume at a point in time
  - For a consistent snapshot, stop the instance first
  - Can only be shared in the region where it was created; copy it to other regions to share it there
- **EBS fast snapshot restore**
