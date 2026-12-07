# Elastic MapReduce (EMR)

- Create **Hadoop** clusters to process and analyze large amounts of data
- Clusters can have hundreds of EC2 instances
- Supports autoscaling and EC2 **spot** instances
- Nodes:
  - **Master node:** manages the cluster
  - **Core node:** runs tasks and stores data
  - **Task node (optional):** runs tasks only (usually spot)
