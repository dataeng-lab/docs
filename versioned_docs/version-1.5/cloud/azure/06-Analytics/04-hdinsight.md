# Azure HDInsight

HDInsight runs managed open-source clusters (Hadoop, Spark, Kafka, HBase, Hive LLAP) on Azure VMs. You choose a cluster type and size; Azure installs, configures and patches the stack. Today it mostly hosts existing Hadoop workloads moved from on-premises.

:::note
**HDInsight on AKS**, the container-based version, was retired on January 31, 2025. Classic HDInsight on VMs is a separate service and is still available. For new platforms, Microsoft points to [Azure Databricks](./02-databricks.md) or [Microsoft Fabric](./03-microsoft-fabric.md).
:::

## Cluster types

| Type | Use for |
|---|---|
| Spark | Batch and streaming processing, notebooks |
| Hadoop | MapReduce and Hive batch jobs |
| Interactive Query (Hive LLAP) | Faster, interactive Hive queries with caching |
| Kafka | Managed Apache Kafka brokers |
| HBase | NoSQL wide-column store on HDFS-compatible storage |

Each HDInsight version (5.x is current) pins specific versions of these components. Check the version's support dates when you create a cluster.

## Storage

- Storage is separate from compute: data lives in [ADLS Gen2](../02-Storage/02-data-lake-gen2.md) or Blob Storage, not on the cluster disks. You can delete a cluster and keep the data.
- That makes **transient clusters** practical: create the cluster, run the jobs, delete it.
- The cluster accesses ADLS Gen2 through a **user-assigned managed identity** with a storage RBAC role.
- ADLS Gen2 ACLs aren't inherited by existing children. When you change permissions on a folder, you must apply the ACL recursively to the files and subfolders already there.
- Hive metastore: use an external Azure SQL Database so table definitions survive cluster deletion.

## Access and tools

- Ambari for cluster management and monitoring.
- **Apache Livy** REST endpoint to submit Spark jobs remotely.
- ODBC/JDBC drivers for tools such as Power BI.
- Jupyter and Zeppelin notebooks on Spark clusters.
- Integrations with Data Factory (HDInsight activities) and Event Hubs (Spark streaming).

## Security

- **Network:** deploy into your own VNet; restrict traffic with NSGs; private link for the cluster endpoints.
- **Authentication:** by default, one cluster admin account. **Enterprise Security Package (ESP)** joins the cluster to a domain through Microsoft Entra Domain Services, so users sign in with their corporate accounts (multi-user).
- **Authorization:** with ESP, **Apache Ranger** policies control access to Hive tables, HDFS paths, Kafka topics and HBase.
- **Auditing:** Ranger audit logs, and logs and metrics sent to [Azure Monitor](../08-Management-Governance/00-monitor.md).
- **Encryption:** at rest by the storage service (Microsoft-managed or customer-managed keys), host encryption for cluster disks; in transit with TLS, and IPsec between cluster nodes when enabled.

## Scaling and cost

- Scale worker nodes manually or with **autoscale** (load-based or schedule-based).
- A cluster is billed per node per hour **for as long as it exists**, even when idle. Stopping isn't possible; delete clusters you don't need.

## When not to use it

- New Spark platforms: Databricks or Fabric give faster runtimes, serverless options and better governance.
- Kafka: also consider [Event Hubs](./06-event-hubs.md) with its Kafka endpoint, which needs no broker management.
