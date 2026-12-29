# Dataproc (Managed Service for Apache Spark)

Dataproc runs Apache Spark, Hadoop and related open-source tools on Google Cloud, either as clusters you create in about 90 seconds or as serverless batches with no cluster at all. Use it to run existing Spark or Hadoop code, or when you need Spark libraries that BigQuery and Dataflow don't offer.

:::note
In April 2026 Google unified Dataproc and Google Cloud Serverless for Apache Spark (formerly Dataproc Serverless, renamed in May 2025) under the name **Managed Service for Apache Spark**. The API, client libraries, `gcloud dataproc` commands and IAM roles keep the Dataproc name.
:::

## Two ways to run Spark

| | Clusters on Compute Engine | Serverless batches and sessions |
|---|---|---|
| What you manage | Cluster size, machine types, image version, autoscaling | Nothing: submit a job, Google provisions and scales the resources |
| Startup | About 90 seconds per cluster | Seconds to a minute per batch |
| Ecosystem | Spark, Hadoop, Hive, Flink, Trino, HBase via components | Spark (PySpark, Scala, SQL, R) |
| Billing | VM, disk and Dataproc fee while the cluster exists | Per resource used by each workload |
| Best for | Many jobs on one cluster, custom components, long-lived interactive clusters | Ad-hoc or scheduled Spark jobs without cluster management |

## Clusters

- **Node types**: one master (or three for high availability), **primary workers** that run tasks and hold HDFS, and optional **secondary workers** that only compute. Secondary workers are usually **Spot VMs**, which are much cheaper but can be reclaimed at any time; Dataproc handles them leaving and joining.
- **Image versions** fix the OS and the versions of Spark, Hadoop and other components (for example 2.2). Pin a version in production.
- **Optional components** add tools at creation: Jupyter, Flink, Trino, Hudi, Iceberg, Delta, Docker, ZooKeeper and others.
- **Initialization actions** are scripts in Cloud Storage that run on every node at startup, for anything not available as a component (extra packages, agents). They slow cluster creation, so prefer custom images when the setup is heavy.
- **Autoscaling policies** add or remove workers based on YARN memory. Scale secondary workers, not primary ones, to avoid moving HDFS data.
- **Scheduled deletion** deletes a cluster after a fixed time or after it has been idle, so forgotten clusters don't keep billing.

```bash
gcloud dataproc clusters create etl-cluster \
  --region=europe-west1 \
  --image-version=2.2-debian12 \
  --master-machine-type=n2-standard-4 \
  --num-workers=2 --worker-machine-type=n2-standard-4 \
  --num-secondary-workers=4 --secondary-worker-type=spot \
  --enable-component-gateway \
  --max-idle=30m
```

## Serverless batches and interactive sessions

- Submit a PySpark, Spark (Java/Scala), SparkR or Spark SQL workload; Google picks the resources and scales executors automatically.
- **Interactive sessions** connect notebooks (BigQuery Studio, Vertex AI Workbench, Jupyter) to serverless Spark.
- Use a custom container image for extra dependencies.

```bash
gcloud dataproc batches submit pyspark gs://my-bucket/jobs/daily_agg.py \
  --region=europe-west1 \
  --deps-bucket=gs://my-bucket/deps \
  -- --date=2026-03-01
```

## Storage: Cloud Storage first

- Read and write data in **Cloud Storage** (`gs://` paths) through the Cloud Storage connector, which is installed by default. Data then survives cluster deletion, so clusters can be **ephemeral**: create one per job or per day and delete it afterwards.
- Use HDFS only for temporary data, such as shuffle-heavy intermediate results.
- The **BigQuery connector** reads and writes BigQuery tables from Spark. The **Bigtable connector** (HBase API) and the Kafka connector cover other sources.
- For a shared Hive metastore across clusters, use **Dataproc Metastore** or, for Iceberg tables, the Lakehouse runtime catalog shared with BigQuery. See [Knowledge Catalog and Lakehouse](./06-knowledge-catalog.md).

## Submitting jobs

```bash
gcloud dataproc jobs submit spark \
  --cluster=etl-cluster --region=europe-west1 \
  --class=org.apache.spark.examples.SparkPi \
  --jars=file:///usr/lib/spark/examples/jars/spark-examples.jar \
  -- 1000

gcloud dataproc jobs submit pyspark gs://my-bucket/jobs/clean.py \
  --cluster=etl-cluster --region=europe-west1
```

Jobs can also be submitted from Airflow (see the [sample DAG](./samples/dataproc_wordcount_dag.py) in [Composer](./04-composer.md)) or from Workflows.

## Access and monitoring

- **Component Gateway** gives authenticated links in the console to the YARN, Spark History, Jupyter and other web UIs. No firewall rules or SSH tunnels needed.
- SSH to a node with `gcloud compute ssh CLUSTER-m --zone=ZONE --tunnel-through-iap`, which goes through Identity-Aware Proxy instead of a public IP.
- Driver output, YARN and Spark logs go to **Cloud Logging**; cluster and job metrics go to **Cloud Monitoring**. A persistent Spark History Server cluster can keep history across ephemeral clusters.

## IAM

- `roles/dataproc.editor` or `roles/dataproc.admin` for people managing clusters; `roles/dataproc.viewer` for read-only access.
- Cluster VMs run as a **service account** (use a dedicated one with `roles/dataproc.worker` plus access to the buckets and tables the jobs need), not the Compute Engine default.
- See [IAM](../01-Security/00-iam.md).

## Dataproc, Dataflow or BigQuery

- **Dataproc**: existing Spark, Hive or Hadoop code; Spark ML or other Spark libraries; teams that already know Spark.
- **Dataflow**: new pipelines, especially streaming, where you don't want to manage clusters. See [Dataflow](./02-dataflow.md).
- **BigQuery**: if the data is in BigQuery and the transformation fits in SQL. BigQuery can also run Spark stored procedures backed by serverless Spark.

The site's [Spark section](../../../data/04-apache-spark/01-introduction.md) covers Spark itself: architecture, partitioning, tuning.

## Gotchas

- Clusters bill while they exist, even when idle. Use `--max-idle` or scheduled deletion, or switch to serverless batches.
- Spot secondary workers can disappear mid-job. Spark retries lost tasks, but long stages on Spot can be slow; keep enough primary workers for shuffle-heavy jobs.
- Image versions reach end of support. Plan upgrades, and test jobs on the new image first.
