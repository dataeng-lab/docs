# EMR

EMR (formerly Elastic MapReduce) runs open-source big data frameworks such as Spark, Hive, Trino, Flink and HBase on AWS. Pick it over Glue when you need control: specific versions, custom configs and libraries, several engines on the same data, or long-running clusters.

## Deployment options

| Option | You manage | Good for |
|---|---|---|
| **EMR on EC2** | Cluster size, instance types, scaling, lifecycle | Full control, HBase, long-running or very large clusters |
| **EMR on EKS** | An existing EKS cluster | Teams already on Kubernetes who want Spark next to their other workloads |
| **EMR Serverless** | Nothing, just submit jobs (Spark or Hive) | Spiky or occasional jobs without cluster tuning |

## EMR on EC2

### Node types

- **Primary node** (called master node in older docs): runs the cluster managers (YARN ResourceManager, HDFS NameNode). One per cluster, or three for high availability.
- **Core nodes:** run tasks and store HDFS data. Removing them risks data loss, so scale them carefully.
- **Task nodes** (optional): run tasks only, no HDFS. The natural place for Spot Instances, since losing one only costs a retry.

### Instance groups vs instance fleets

- **Instance groups:** one instance type per node group. Simple.
- **Instance fleets:** a mix of up to 5 instance types (30 with allocation strategies) per node type, with On-Demand and Spot targets. Better Spot availability.

### Storage

- **S3 via EMRFS:** the normal place for input and output. Data outlives the cluster, so you can run **transient clusters**: start, run the job, terminate.
- **HDFS** on core nodes: fast scratch space for intermediate data. Gone when the cluster terminates.
- Use the Glue Data Catalog as the Hive metastore so tables survive the cluster too.

### Scaling and cost

- **Managed scaling:** EMR resizes the cluster based on YARN metrics within the limits you set.
- Spot for task nodes, Graviton instances, and terminating idle clusters (auto-termination) are the main cost levers.

## Applications

Spark, Hive, Trino, Presto, Flink, HBase, Hudi, Iceberg, Delta Lake, JupyterHub, Livy and others. You pick the set and the versions through the EMR release label (e.g. `emr-7.x`).

## Tools

- **EMR Studio:** managed Jupyter notebooks that attach to EMR on EC2, EMR on EKS or EMR Serverless.
- **Steps:** submit jobs to a running cluster through the API; useful from Step Functions or Airflow.
- **Bootstrap actions:** scripts that run on every node at startup (install packages, tweak configs).

## Security

- IAM roles: a service role for EMR, and an instance profile (EC2 role) for what jobs can access.
- Security configurations: encryption at rest (S3, local disks) and in transit (TLS), Kerberos authentication.
- Runtime roles and Lake Formation integration for fine-grained access to tables.
- Clusters run in a VPC subnet; private subnets need a NAT gateway or VPC endpoints to reach S3 and other services.

## EMR, Glue or EMR Serverless?

- **Glue:** Spark ETL with the least setup; fine for most pipelines.
- **EMR Serverless:** Spark or Hive jobs with more control over versions and configs than Glue, still no cluster.
- **EMR on EC2:** you need HBase, Trino or Flink clusters, persistent clusters, custom AMIs, or the lowest cost at very large, steady scale.
