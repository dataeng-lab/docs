# Composer (Managed Service for Apache Airflow)

Cloud Composer is managed **Apache Airflow** on Google Cloud. You write workflows as Python DAGs, drop them in a Cloud Storage bucket, and Composer schedules and runs them, with Google handling the Airflow components, upgrades and scaling. Use it to orchestrate multi-step data pipelines across BigQuery, Dataproc, Dataflow and services outside Google Cloud.

:::note
On April 28, 2026 Google renamed Cloud Composer to **Managed Service for Apache Airflow** (short form "Managed Airflow"). The API, client libraries, `gcloud composer` commands and IAM roles keep the Composer name.
:::

## Architecture

An **environment** is one Airflow installation. It contains:

- **Scheduler**, **workers**, **triggerer** (for deferrable operators) and **DAG processor**, running on GKE. In Composer 3 this runs in a Google-managed tenant project, so you don't see or manage the cluster.
- The **Airflow web server** (UI), protected by Google sign-in and IAM.
- An Airflow **metadata database** on Cloud SQL, also managed by Google.
- A **Cloud Storage bucket** with `dags/`, `plugins/`, `data/` and `logs/` folders. Composer syncs the bucket to the Airflow components.

## Versions

- **Composer 3** is the current generation: the infrastructure is fully managed, environments scale workers automatically, and networking is simpler.
- **Composer 1 and Composer 2.0.x environments reach end of life on September 15, 2026**, after which they can't be used. Composer 2 versions 2.1 and later remain supported, but migrate to Composer 3 for new work.
- Each Composer image pins an Airflow version. Airflow 3 is available on Composer 3; check the release notes for its status and for which Airflow 2 versions are still supported.

## Scaling and sizing

- Choose an **environment size** (small, medium, large), which sets the capacity of the managed database and web server.
- Set **min and max workers** and the CPU and memory per worker; Composer adds workers when tasks queue up.
- Workers are for orchestration: they should start jobs elsewhere (BigQuery, Dataproc, Dataflow) rather than process large data themselves.

## Deploying DAGs

- Copy the DAG file into the environment bucket's `dags/` folder; Airflow picks it up within a minute or so.

  ```bash
  gcloud composer environments storage dags import \
    --environment=data-orchestrator --location=europe-west1 \
    --source=dags/daily_sales.py
  ```

- In practice, use CI/CD (Cloud Build or GitHub Actions) to lint and test DAGs, then sync the `dags/` folder.
- Install extra Python packages as PyPI packages in the environment configuration, not in the DAG folder.

## Airflow in brief

- **DAG**: a workflow, as a graph of tasks with a schedule.
- **Task**: one unit of work, created from an **operator** (run a BigQuery job, submit a Dataproc job, call an HTTP API). **Sensors** wait for a condition (a file in Cloud Storage, a partition in BigQuery).
- **Deferrable operators** release their worker slot while waiting and let the triggerer poll instead, which saves worker capacity for long waits.
- **XCom** passes small values between tasks. Don't pass datasets through XCom; pass a table name or a `gs://` path.
- **Connections and variables** hold configuration. Store secrets in **Secret Manager** and configure it as the Airflow secrets backend. See [Cloud KMS and Secret Manager](../01-Security/01-kms-secrets.md).
- The Google provider package (`apache-airflow-providers-google`) has operators for BigQuery, Dataproc, Dataflow, Cloud Storage, Pub/Sub, Vertex AI and most other services.

## A minimal DAG

```python
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "data-eng",
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
    "email": ["alerts@example.com"],
    "email_on_failure": True,
}

with DAG(
    dag_id="helloworld_dag",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    default_args=default_args,
) as dag:
    task_1 = BashOperator(task_id="task_1", bash_command='echo "Hello from task 1"')
    task_2 = BashOperator(task_id="task_2", bash_command='echo "Hello from task 2"')

    task_1 >> task_2
```

- `schedule` replaces the older `schedule_interval` argument.
- `catchup=False` stops Airflow from running every missed interval since `start_date` when the DAG is first deployed.

A fuller example, [dataproc_wordcount_dag.py](./samples/dataproc_wordcount_dag.py), creates a Dataproc cluster, runs a Hadoop job, and deletes the cluster even if the job fails (trigger rule `ALL_DONE`).

## Composer, Workflows or Cloud Scheduler

| | Composer (Managed Airflow) | Workflows | Cloud Scheduler |
|---|---|---|---|
| What it is | Full Airflow | Serverless orchestration of HTTP calls and Google APIs, defined in YAML | Managed cron that triggers an HTTP endpoint, Pub/Sub topic or job |
| Cost model | Environment runs continuously | Per step executed | Per job per month |
| Strengths | Rich operators, backfills, dependencies, retries, a UI data teams know | Cheap, fast to start, no infrastructure | Simplest possible scheduling |
| Choose it when | Many interdependent data pipelines | A handful of service calls in sequence | One job on a schedule |

See [Integration](../07-integration.md) for Workflows and Cloud Scheduler.

## Gotchas

- An environment costs money all the time, even when no DAG runs. For a few simple scheduled jobs, Workflows or Cloud Scheduler is far cheaper.
- Heavy top-level code in DAG files (API calls, database queries) runs every time the scheduler parses the file. Keep the top level light.
- Pin package versions; an environment update that pulls a new library version can break DAGs.
- Plan Composer and Airflow upgrades: images reach end of support on a regular schedule.

AWS equivalent: [MWAA](../../aws/06-Analysis-Bigdata/08-orchestration.md).
