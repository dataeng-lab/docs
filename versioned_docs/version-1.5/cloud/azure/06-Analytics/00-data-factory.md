# Azure Data Factory

Azure Data Factory (ADF) is Azure's managed service for moving and orchestrating data. You build pipelines that copy data between more than 90 connectors, call compute services (Databricks, SQL, Functions) and run on a schedule or on events. Use it as the glue of a batch data platform. It is not a heavy transformation engine; mapping data flows are the exception.

## Building blocks

- **Pipeline:** a logical group of activities that run together, in sequence or in parallel.
- **Activity:** one step. Three kinds:
  - Data movement: **Copy**.
  - Transformation: **Data flow**, Databricks notebook/JAR/Python, stored procedure, Synapse notebook, HDInsight, Azure Function.
  - Control flow: **Lookup**, **Get Metadata**, **ForEach**, **If Condition**, **Switch**, **Until**, **Wait**, **Web**, **Execute Pipeline**, **Set Variable**, **Fail**.
- **Linked service:** a connection string to a data store or compute service (like a connection in other tools). Store secrets in [Key Vault](../01-Identity-Security/02-key-vault.md), not in the linked service.
- **Dataset:** a named view of data inside a linked service (a table, a folder, a file pattern).
- **Integration runtime (IR):** the compute that actually runs copies and dispatches activities.
- **Trigger:** what starts a pipeline run.

## Integration runtimes

| IR | Runs where | Use for |
|---|---|---|
| Azure IR | Microsoft-managed, in an Azure region (optionally in a managed VNet) | Cloud-to-cloud copies, data flows, public or private-endpoint sources |
| Self-hosted IR | Software you install on a Windows machine in your network or a VM | On-premises sources, or sources in a private network ADF can't reach |
| Azure-SSIS IR | Managed cluster that runs SSIS packages | Lifting existing SSIS packages to Azure |

- Install self-hosted IR on at least two nodes for high availability. It needs outbound HTTPS only; no inbound ports.
- **Managed VNet + managed private endpoints:** the Azure IR runs inside a Microsoft-managed virtual network and reaches your storage, SQL or Key Vault through private endpoints, so sources can keep public access disabled.

## Triggers

- **Schedule:** wall-clock schedule (every day at 02:00).
- **Tumbling window:** fixed, contiguous, non-overlapping intervals. Each run gets its window start and end, supports **backfill** of past windows, retries and dependencies on other tumbling-window triggers. The usual choice for time-partitioned loads.
- **Storage event:** fires when a blob is created or deleted in Blob Storage or ADLS Gen2 (through Event Grid).
- **Custom event:** fires on events published to an Event Grid topic.
- Manual and API runs are also possible.

## Parameters and expressions

- Pipelines, datasets and linked services take **parameters**, so one pipeline can serve many tables.
- Expressions use `@` syntax, for example `@pipeline().parameters.tableName`, `@utcNow()`, `@activity('Lookup1').output.firstRow.watermark`.
- **Variables** hold values within a run. **Global parameters** are shared across a factory.

## Mapping data flows

- Visual transformations (joins, aggregates, derived columns, pivots, SCD logic) that ADF compiles to Spark and runs on a managed cluster.
- No code and no cluster to manage, but there is a cluster start-up delay of a few minutes unless you set a time to live on the IR.
- Billed per vCore-hour while the cluster runs.
- For complex logic or large-scale engineering, Databricks or Fabric notebooks are usually easier to test and version.

## Common patterns

- **Incremental copy with a watermark:** a Lookup reads the last high-water mark (a timestamp or ID) from a control table, a Copy loads rows newer than it, then a stored procedure updates the mark.
- **Metadata-driven copy:** a control table lists sources, targets and load types. A Lookup reads it and a ForEach runs a parameterized Copy for each row. One pipeline handles hundreds of tables.
- **Change data capture:** some connectors support native CDC, and ADF has a top-level CDC resource for continuous loads from supported sources.

## Monitoring

- The Monitor hub shows pipeline, activity and trigger runs, with inputs, outputs and errors. Failed runs can be rerun from the failed activity.
- Send diagnostics to Log Analytics for longer retention and queries, and set alerts in [Azure Monitor](../08-Management-Governance/00-monitor.md) (for example on failed pipeline runs).

## CI/CD

- Connect the factory to Git (Azure Repos or GitHub). You work in feature branches and merge to the collaboration branch.
- **Publishing** generates ARM templates of the whole factory in the `adf_publish` branch (or you build them with the npm package in a pipeline, which is now the recommended approach).
- Deploy those templates to test and production factories with parameter files per environment. Stop triggers before deployment and restart them after.

## Pricing drivers

- Orchestration: per activity run (cheaper on Azure IR than self-hosted IR).
- Copy: **DIU-hours** (Data Integration Units) on Azure IR, or hours on self-hosted IR.
- Data flows: vCore-hours of the Spark cluster.
- Watch out for ForEach loops over thousands of items, each paying for several activity runs.

## ADF, Synapse pipelines and Fabric Data Factory

| | Azure Data Factory | Synapse pipelines | Data Factory in Fabric |
|---|---|---|---|
| Engine | ADF | Same engine as ADF, inside a Synapse workspace | Next generation, SaaS |
| Compute | Integration runtimes | Integration runtimes | Fabric capacity |
| Extras | SSIS IR, mature CI/CD | Close to Synapse SQL and Spark | Dataflow Gen2 (Power Query), copy jobs, mirroring, OneLake |
| Direction | Supported, stable | Supported, little new investment | Where Microsoft adds most new features |

For a new platform built on Fabric, use Fabric Data Factory. For an Azure-native platform with Databricks, ADF remains the common choice. See [Microsoft Fabric](./03-microsoft-fabric.md).

## Gotchas

- ADF doesn't do row-level logic well. Push transformations to a SQL engine, Spark or data flows.
- Copy activity schema mapping breaks quietly when the source adds columns; use explicit mappings or schema drift options deliberately.
- A self-hosted IR is a single point of failure unless you add nodes.
