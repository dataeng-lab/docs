# Dataflow

Dataflow is Google Cloud's managed runner for **Apache Beam** pipelines. You write a pipeline once with the Beam SDK (Java, Python or Go), and Dataflow provisions workers, scales them, rebalances work, and tears everything down when the job ends. It's the usual choice for streaming pipelines (Pub/Sub to BigQuery) and for batch ETL that doesn't fit in SQL.

## The Beam model

- **Pipeline**: the whole graph of steps.
- **PCollection**: a distributed, immutable dataset flowing between steps. Bounded (batch) or unbounded (streaming).
- **PTransform**: a step. Built-in ones include `ParDo` (apply a `DoFn` to each element), `GroupByKey`, `Combine`, `Flatten`, `Partition`, and I/O connectors (BigQuery, Pub/Sub, Cloud Storage, Kafka, JDBC...).
- **Runner**: what executes the pipeline. Dataflow is one runner; the same code runs locally with the Direct runner, or on Flink or Spark.
- The same code handles **batch and streaming**: switch the source from files to Pub/Sub and the pipeline logic stays the same.

## Windows, watermarks and triggers

Streaming aggregations need to know which events to group. That's what windows do.

| Window | Groups events into | Example |
|---|---|---|
| Fixed (tumbling) | Non-overlapping intervals of equal size | Counts per 1-minute window |
| Sliding (hopping) | Overlapping intervals | 10-minute average updated every minute |
| Session | Bursts of activity separated by a gap | User sessions with a 30-minute inactivity gap |
| Global | One window for everything (the default) | Batch jobs |

- **Event time vs processing time**: windows use the event's timestamp, not when Dataflow saw it.
- **Watermark**: Dataflow's estimate of how far event time has progressed. When the watermark passes the end of a window, the window is considered complete.
- **Triggers** decide when to emit results: at the watermark, early (speculative results every N seconds), and late (when late data arrives).
- **Allowed lateness**: how long after the watermark a window still accepts late events. Later events are dropped.
- Streaming jobs on Dataflow process each record **exactly once** in terms of state and output to sinks that support it (BigQuery Storage Write API, for example).

## What Dataflow manages for you

- **Autoscaling**: adds or removes workers based on backlog and CPU (horizontal autoscaling). Set a maximum number of workers to cap cost.
- **Dynamic work rebalancing**: when one worker lags behind (a straggler, often caused by uneven data), Dataflow splits its remaining work and gives part of it to idle workers.
- **Streaming Engine** moves streaming state and shuffle out of the worker VMs into a Google-managed backend. Workers are smaller, autoscaling reacts faster, and updates are less disruptive. Recommended for streaming jobs.
- **Dataflow Shuffle** does the same for batch `GroupByKey` operations.
- **Right fitting** lets different steps use different worker types (for example GPUs only for an inference step).
- Pipelines run in one **region** that you choose; workers stay in that region.

## Templates

- **Classic templates**: the pipeline graph is built when you stage the template; limited runtime parameters.
- **Flex templates**: the pipeline is packaged as a container image, so the graph can depend on runtime parameters. Use Flex templates for new work.
- **Google-provided templates** cover common jobs without writing code: Pub/Sub to BigQuery, Cloud Storage text to BigQuery, Datastream to BigQuery, JDBC to BigQuery, Bigtable exports, and more.

```bash
gcloud dataflow flex-template run "pubsub-to-bq-$(date +%Y%m%d-%H%M%S)" \
  --region=europe-west1 \
  --template-file-gcs-location=gs://dataflow-templates-europe-west1/latest/flex/PubSub_to_BigQuery_Flex \
  --parameters=inputSubscription=projects/my-project/subscriptions/events-sub,outputTableSpec=my-project:analytics.events
```

## Updating a running streaming job

You can't edit a running job in place, but you have three options:

1. **Update** (`--update` with the same job name): Dataflow replaces the job and keeps the in-flight data and state. It works if the new graph is compatible. If you renamed transforms, pass `--transform_name_mapping` to map old names to new ones. Changing windowing or coders may make the update fail the compatibility check.
2. **Drain, then start the new job**: the old job stops reading, finishes processing buffered data and closes open windows early, then stops. No data loss, but windows are emitted incomplete.
3. **Snapshot**: save the job's state, then start the new job from the snapshot.

Cancelling a streaming job drops buffered data, so use it only when that's acceptable.

## Error handling: dead-letter outputs

A single bad record (malformed JSON, a schema mismatch) shouldn't crash a pipeline. Catch errors inside the `DoFn`, send the failing records to a separate output, and write that output somewhere you can inspect and replay it later (a BigQuery error table or a Cloud Storage folder).

```python
import json
import apache_beam as beam

class ParseEvent(beam.DoFn):
    def process(self, line):
        try:
            yield json.loads(line)
        except Exception as err:
            yield beam.pvalue.TaggedOutput("errors", {"raw": line, "error": str(err)})

results = lines | beam.ParDo(ParseEvent()).with_outputs("errors", main="parsed")
results.parsed | "WriteGood" >> beam.io.WriteToBigQuery("analytics.events")
results.errors | "WriteBad" >> beam.io.WriteToBigQuery("analytics.events_errors")
```

## Beam best practices

- Use **schemas** (Beam Rows, dataclasses or `NamedTuple`) instead of raw dicts so transforms are clearer and some optimizations apply.
- Keep `DoFn`s small and stateless where possible. Set up expensive clients (database connections, models) in `setup()`, not per element.
- Avoid hot keys: a single key with most of the data limits parallelism in `GroupByKey`. Add a random shard to the key, or use `Combine` with fanout.
- Prefer `Combine` over `GroupByKey` followed by a manual aggregation; combiners pre-aggregate on each worker before the shuffle.
- Test transforms locally with the Direct runner and `TestPipeline` before launching on Dataflow.
- In Java, AutoValue classes give you schema-aware, immutable value types.

## Identities and IAM

Three identities are involved when a job runs:

- **Your user (or CI service account)** launches the job and needs a Dataflow role: `roles/dataflow.viewer`, `roles/dataflow.developer` or `roles/dataflow.admin`.
- **The Dataflow service agent** (`service-PROJECT_NUMBER@dataflow-service-producer-prod.iam.gserviceaccount.com`) is Google-managed. It creates and manages the worker VMs in your project.
- **The worker service account** (formerly called the controller service account) is what the pipeline code runs as. It needs `roles/dataflow.worker` plus access to the sources and sinks (Pub/Sub, BigQuery, Cloud Storage). Use a dedicated account per pipeline rather than the Compute Engine default.

See [IAM](../01-Security/00-iam.md).

## Security and networking

- Run workers with **private IPs only** (`--no_use_public_ips`) and reach Google APIs through Private Google Access.
- Run in a **Shared VPC** subnet managed by a host project.
- Encrypt pipeline state and temporary data with **CMEK**.
- The region you choose controls where processing happens (data locality).

## Quotas

- **CPUs** and **in-use IP addresses** per region (Compute Engine quotas) limit how many workers can start. Jobs that can't get workers stay queued or fail to scale.
- **Persistent disk** quota per region (each worker has a boot disk, and batch jobs without Dataflow Shuffle use extra disk).
- Dataflow has its own limits on concurrent jobs per project.

## Dataflow, Dataproc or BigQuery

| | Dataflow | Dataproc (Spark) | BigQuery SQL |
|---|---|---|---|
| Programming model | Apache Beam | Spark, Hadoop and ecosystem | SQL |
| Streaming | First-class, exactly-once, event-time windows | Spark Structured Streaming | Continuous queries, streaming inserts |
| Operations | Serverless | Clusters or serverless batches | Serverless |
| Best for | New streaming pipelines, Pub/Sub to BigQuery | Existing Spark/Hadoop code, Spark libraries | Transformations of data already in BigQuery |

If the data is already in BigQuery and the logic fits in SQL, stay in BigQuery. See [Dataproc](./03-dataproc.md) and the site's [Spark Structured Streaming](../../../data/04-apache-spark/07-structured-streaming.md) notes for the Spark side.
