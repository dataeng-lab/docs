# Bigtable

- High-performance and massively scalable NoSQL database
- What is it used for?
  - High-throughput analytics
  - Huge datasets
- **Access control**
  - Project level or instance level
  - Read/Write/Manage access

## Features

- No-ops (servers)
- An instance is a group of nodes (cluster)
- Auto-scaling
- Two instance types:
  - **Dev:** low cost, single node and no replication
  - **Prod:** replication is available and throughput guarantee

## Replicates and changes

- Synchronize data between clusters
- Resizing: add or remove a node without downtime
- Changing disk type (ex: from HDD to SSD) requires a new instance

## Interacting with Bigtable

- Using the **cbt** tool (recommended)
- With **HBase shell**

## Example

- `echo -e "project = [PROJECT_ID]\ninstance = [INSTANCE_ID]" > ~/.cbtrc`
- Create table `cbt createtable my-table`
- Add column family `cbt createfamily my-table cf1`
- Add to row 1 the value to column c1 `cbt set my-table r1 cf1:c1=test-value`
- Read table `cbt read my-table`
- Delete table `cbt deletetable my-table`

## Schema Design ??

## Tall and Narrow Tables ??

## Key ??

## IAM

- Project, instance and table level
