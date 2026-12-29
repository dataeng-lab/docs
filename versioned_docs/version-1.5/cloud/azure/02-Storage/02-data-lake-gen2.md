# Data Lake Storage Gen2

Azure Data Lake Storage (ADLS) Gen2 is Blob Storage with a **hierarchical namespace** turned on. You get the price and tiers of Blob Storage plus real directories and POSIX-style permissions, which is what Spark, Databricks, Synapse and Fabric expect from a data lake. If you're building a lake on Azure, this is the storage layer.

:::note
ADLS Gen1 was a separate service. It was retired on February 29, 2024. "Data Lake Storage" now always means Gen2.
:::

## Enabling it

- Tick "hierarchical namespace" when you create a Standard general-purpose v2 or Premium block blob account.
- An existing account can be upgraded, but the change is **one-way**, and some blob features must be off first. Test on a copy.

## Why the hierarchical namespace matters

- **Real directories.** Renaming or deleting a directory is a single atomic metadata operation. In a flat namespace it means copying or deleting every blob under the prefix. Spark jobs that write to a temporary folder and rename it at the end depend on this.
- **ACLs on directories and files**, not just on containers.
- **Faster listings** of directory contents.

## Drivers and URIs

![Azure Data Lake Storage architecture](../screenshots/azure-datalake.png)

- **ABFS** (Azure Blob File System) is the Hadoop driver for Gen2. Use the TLS form:

  ```text
  abfss://<container>@<account>.dfs.core.windows.net/<path>
  ```

- The same data is still reachable through the Blob endpoint (`blob.core.windows.net`) and Blob APIs (multi-protocol access).
- **WASB(S)** is the old Hadoop driver for flat Blob Storage. It's legacy; use ABFSS.

## Access control

Two layers work together:

1. **Azure RBAC** at account or container level. Data roles such as Storage Blob Data Reader, Contributor and Owner. See [RBAC](../01-Identity-Security/01-rbac.md).
2. **POSIX-like ACLs** on each directory and file: read (r), write (w) and execute (x, needed to traverse a directory) for the owning user, owning group, named users, named groups, service principals and managed identities.

How they combine:

- RBAC is evaluated first. If a role grants the action, access is allowed and ACLs aren't checked.
- If no role grants it, ACLs decide.
- So give broad roles sparingly and use ACLs for fine-grained folder access. Storage Blob Data Owner bypasses ACLs.
- Shared Key and account SAS bypass both RBAC and ACLs.

Two kinds of ACL:

- **Access ACL:** controls access to that directory or file.
- **Default ACL:** a template on a directory, copied to **new** children created under it.
- ACLs aren't inherited retroactively. Changing a default ACL doesn't touch existing files. To change a whole existing tree, use a recursive ACL update (portal, CLI, SDK, Storage Explorer).
- Grant access to **Entra groups**, not individual users, so membership changes don't require rewriting ACLs on millions of files.

## Organizing the lake

- A common layout is zones, also called the medallion architecture:
  - **raw / bronze:** data as it landed, immutable, kept for reprocessing
  - **curated / silver:** cleaned, deduplicated, conformed, usually Delta or Parquet
  - **gold:** aggregated, business-ready tables for reporting
- Use a container or top-level directory per zone, and separate accounts when environments (dev, prod) or security boundaries differ.
- Partition by the columns you filter on, usually date: `sales/year=2026/month=12/day=08/`. Don't over-partition into thousands of tiny folders.
- Aim for files of roughly 100 MB to 1 GB. Millions of small files make listings, Spark planning and transaction costs worse. Compact them regularly (Delta `OPTIMIZE` does this).
- Use open table formats (Delta Lake, Apache Iceberg) for ACID updates, schema evolution and time travel on top of the files.

## Engines that use it

- [Azure Databricks](../06-Analytics/02-databricks.md): Unity Catalog external locations point at ADLS paths.
- [Synapse Analytics](../06-Analytics/01-synapse-analytics.md): serverless SQL and Spark pools query the lake directly.
- [Microsoft Fabric](../06-Analytics/03-microsoft-fabric.md): OneLake shortcuts expose ADLS data without copying it.
- [Data Factory](../06-Analytics/00-data-factory.md): copies data in and out.
- HDInsight clusters, using managed identities to reach the account.

## Gotchas

- Some Blob features are limited or behave differently with a hierarchical namespace. Check feature support before relying on one (for example point-in-time restore or certain object replication setups).
- The `x` permission on every parent directory is needed to reach a file. A user with `r` on the file but no `x` on its folder gets "access denied".
- There's a limit on ACL entries per file or directory. Another reason to grant to groups.
- Private endpoints are per sub-resource: create one for `dfs` and one for `blob` if clients use both endpoints.
