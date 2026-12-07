# EBS (Elastic Block Store)

- Storage volumes to attach to EC2 instances
- Encryption is **disabled** by default
- Encryption can be enabled for all EBS volumes in EC2 settings
- Snapshot from encrypted volume is **always** encrypted
- Instances created from an encrypted AMI are also encrypted
- Encryption doesn't impact instance performance
- EBS Encryption
  - Data is encrypted ***at-rest*** and ***in-transit***

- **EBS-Optimization**
  - Separate Storage Path from Network Path

- Types
  - Solid State Drives (SSD)
    - **General Purpose SSD (gp2):** suitable for boot disks and general applications
    - **General Purpose SSD (gp3):** suitable for high performance applications
    - **Provisioned IOPS (io1):** for OLTP and latency-sensitive applications
    - **Provisioned IOPS (io2):** for OLTP and latency-sensitive applications (with a greater number of IOPS)
  - Hard Disk Drives (HDD)
    - **Throughput Optimized HDD:** for big data, warehouse and ETL
    - **Cold HDD (sc1):** less frequently accessed data and low cost applications

- When creating EC2 instances, you can only use the following EBS volume types as boot volumes: gp2, gp3, io1, io2, and Magnetic (Standard)
- Using **EBS Multi-Attach**, you can attach the same EBS volume to multiple EC2 instances in the **same AZ**. Each EC2 instance has full read/write permissions
- Multi-attach feature can only be enabled on EBS Provisioned IOPS io2 or io1 volumes

## Volumes and Snapshot

- **Volumes**
  - Are where the data is stored
  - They are always in the same AZ as EC2
  - Can be resized on the fly
  - Can change the volume type on the fly
- **Snapshot**
  - It's a current state of the volume at a point in time
  - For consistent snapshot it's recommended to stop the instance, then take the snapshot
  - Snapshots can only be shared in the region where they are created, to share them with other regions we need to copy them to those regions
- **EBS fast snapshot restore**
