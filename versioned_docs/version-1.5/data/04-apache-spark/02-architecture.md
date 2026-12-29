---
title: Architecture
---

# Spark Architecture

A Spark application is made of **one driver** and **many executors**, which run on machines provided by a
**cluster manager**.

```text
                 ┌──────────────────────┐
                 │        Driver        │  your main program, SparkSession,
                 │  (plans + schedules) │  builds the plan, schedules tasks
                 └──────────┬───────────┘
                            │ asks for resources
                 ┌──────────▼───────────┐
                 │   Cluster manager    │  YARN, Kubernetes, Standalone
                 └──────────┬───────────┘
           ┌────────────────┼────────────────┐
     ┌─────▼─────┐    ┌─────▼─────┐    ┌─────▼─────┐
     │ Executor  │    │ Executor  │    │ Executor  │  run tasks, keep cached
     │ (tasks)   │    │ (tasks)   │    │ (tasks)   │  data and shuffle files
     └───────────┘    └───────────┘    └───────────┘
```

## Driver

The **driver** is the process that runs your `main` program and owns the `SparkSession`. It:

- turns your code into an execution plan,
- splits the plan into stages and tasks,
- asks the cluster manager for executors and sends them tasks,
- tracks progress and retries failed tasks,
- receives results of actions such as `collect()`.

If the driver dies, the whole application dies.

:::warning
`collect()` brings the entire result back to the driver. On a large dataset this is the classic way to get an
out-of-memory error on the driver. Use `show()`, `take(n)` or write the result to storage instead.
:::

## Executors

**Executors** are JVM processes on the worker machines. Each executor:

- runs tasks, one per CPU core assigned to it (`spark.executor.cores`),
- stores cached data in memory or on local disk,
- writes and serves shuffle files to other executors.

Executors live for the whole application (unless dynamic allocation removes idle ones, see
[Tuning](./06-tuning.md)).

## Cluster managers

The cluster manager provides the machines. Spark itself doesn't care which one you use.

| Cluster manager | Typical use |
|---|---|
| **Local** (`master("local[*]")`) | Development and tests on one machine, using all cores |
| **Standalone** | Spark's own simple cluster manager |
| **YARN** | Hadoop clusters, Amazon EMR, Cloudera |
| **Kubernetes** | Containerized platforms; the common choice for new deployments |

:::note
Apache Mesos support was deprecated in Spark 3.2 and removed in Spark 4.0. Don't start new work on it.
:::

## Deploy modes

The deploy mode decides **where the driver runs**.

| | Client mode | Cluster mode |
|---|---|---|
| **Driver runs on** | The machine where you ran `spark-submit` | A machine inside the cluster |
| **If your laptop disconnects** | The application dies | The application keeps running |
| **Good for** | Notebooks, interactive shells, debugging | Production and scheduled jobs |

```bash
spark-submit --master yarn --deploy-mode cluster my_job.py
```

## From code to tasks: job, stage, task

Spark splits work in three levels:

- **Job**: created by each **action** (`count`, `write`...). One script can trigger several jobs.
- **Stage**: a job is cut into stages at every **shuffle** (a wide transformation such as `groupBy` or
  `join`). Inside a stage, all steps run one after the other on the same partition, without moving data.
- **Task**: a stage runs as one task **per partition**. A task is the unit of work sent to one executor core.

For example, reading 200 partitions, filtering, then grouping into 50 partitions gives one job with two
stages: 200 tasks for read and filter, then 50 tasks for the aggregation.

The **Spark UI** (port 4040 on the driver, or the History Server after the fact) shows jobs, stages and
tasks. It is the first place to look when a job is slow.

## How Spark reads configuration

The same setting can be given in several places. Spark applies them in this order, **highest priority
first**:

1. Values set in code on the `SparkSession` builder or `SparkConf`.
2. Flags passed to `spark-submit` (`--conf key=value`, `--executor-memory`...).
3. Values in `conf/spark-defaults.conf`.
4. Spark's built-in defaults.

```python
spark = (
    SparkSession.builder
    .appName("my-job")
    .config("spark.sql.shuffle.partitions", "400")
    .getOrCreate()
)
```

:::tip
`getOrCreate()` returns the existing session if there is one. In a notebook where a session already
exists, settings such as executor memory are silently ignored because the executors are already running.
Put resource settings in `spark-submit` or the cluster configuration rather than in code.
:::

Some settings (`spark.sql.*`) can be changed at runtime with `spark.conf.set(...)`. Resource settings
(executor memory, cores) can't: they are fixed when the application starts.
