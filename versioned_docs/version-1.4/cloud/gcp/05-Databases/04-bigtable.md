# Bigtable

Bigtable is a wide-column NoSQL database for very large datasets with high read and write throughput and single-digit millisecond latency. Think time series, IoT readings, ad tech events, user activity and ML features: billions of rows looked up or scanned by key. It's the system HBase was modeled on, and it speaks the HBase API.

## Architecture

- An **instance** contains one or more **clusters**; each cluster lives in one zone and has **nodes**.
- Nodes serve requests; data sits in Colossus (Google's distributed file system), not on the nodes. Adding or removing nodes is fast and needs no data copy, and resizing has no downtime.
- Storage type, **SSD** (default, low latency) or **HDD** (cheaper, for large batch-oriented data), is chosen per cluster and can't be changed. Changing it means a new cluster.
- **Autoscaling** adjusts nodes based on CPU and storage targets. A cluster has at least one node.

## Replication

- Add clusters in other zones or regions for availability and to serve reads near users. Replication between clusters is **eventually consistent**.
- **App profiles** decide how each application's traffic is routed: single-cluster routing (read-your-writes, needed for single-row transactions) or multi-cluster routing (automatic failover to the nearest available cluster).

## Data model

- A table has rows, each identified by a **row key**. Rows are sorted by row key.
- Columns are grouped into **column families**. A cell is (row, column family:qualifier, timestamp) and can hold several timestamped versions.
- Empty cells take no space, so tables can be sparse with millions of columns.
- Operations on a single row are atomic. There are **no multi-row transactions**, no joins and no secondary indexes.

## Schema design

The row key is the only index. Design it around the queries you'll run.

- **Put what you query by first.** For "readings of sensor X between two times", use `sensorX#20261208T1200`. A query then becomes a fast range scan.
- **Avoid hotspots.** Keys that start with a timestamp or a sequential ID send all writes to one node. Put a high-cardinality field first (**field promotion**), add a hash prefix (**salting**), or reverse domains (`com.example.www`).
- **Tall and narrow tables** (one row per event, few columns) usually beat wide tables with one row per entity and a column per event. They keep rows small and scans efficient.
- Keep **column families few** (a handful) and stable; qualifiers can be many and dynamic.
- Size guidance: keep cells under about 10 MB and rows under about 100 MB.
- Set **garbage collection policies** per column family (max versions or max age) so old versions are removed.
- Use **Key Visualizer** to find hot key ranges.

## Interacting with Bigtable

- **`cbt`** CLI (part of the gcloud CLI) for admin and quick reads. See [Tools](../09-Deployment/02-tools.md).

  ```bash
  echo -e "project = my-project\ninstance = my-instance" > ~/.cbtrc
  cbt createtable readings
  cbt createfamily readings m
  cbt set readings sensor42#20261208T1200 m:temp=21.5
  cbt read readings prefix=sensor42#
  cbt deletetable readings
  ```

- **HBase client** for existing HBase applications, and client libraries for Java, Go, Python and others.
- **BigQuery** can query Bigtable as an external table, and Dataflow and Spark have connectors. See [BigQuery](../06-Analytics/00-bigquery.md) and [Dataproc](../06-Analytics/03-dataproc.md).
- Access is controlled with IAM at project, instance or table level.

## Bigtable, BigQuery or Firestore?

| | Bigtable | BigQuery | Firestore |
|---|---|---|---|
| Access pattern | Key lookups and range scans, very high throughput | Large analytical scans and aggregations | Document reads and simple queries |
| Latency | Milliseconds | Seconds | Milliseconds |
| Query language | Key-based API (plus SQL via BigQuery or Bigtable SQL) | SQL | SDK queries |
| Fits | Time series, IoT, events, features | Warehouse, BI | App backends |

## When not to use it

- Small datasets (under about 1 TB): the minimum cost and key design effort don't pay off. Use Firestore or Cloud SQL.
- Need for joins, secondary indexes or multi-row transactions: use Spanner or a relational database.
