# Workflow orchestration

A pipeline is rarely a single job. You need to run steps in order, retry failures, backfill dates and get alerted. AWS has several orchestrators that overlap; this page compares them.

## Options

| Service | What it is | Good for |
|---|---|---|
| **Amazon MWAA** | Managed Apache Airflow | Many pipelines with dependencies, backfills, teams that already know Airflow |
| **AWS Step Functions** | Serverless state machines, defined in JSON (ASL) or visually | Event-driven workflows across AWS services, short or long running |
| **Glue workflows and triggers** | Orchestration built into Glue | Chaining a few Glue jobs and crawlers |
| **EventBridge Scheduler** | Cron and one-off schedules for any AWS API target | Starting a single job or state machine on a schedule |
| **AWS Data Pipeline** | Legacy orchestrator (maintenance) | Existing pipelines only |

## Amazon MWAA

- AWS runs the Airflow scheduler, web server and workers; you upload DAGs, plugins and `requirements.txt` to S3.
- Environments come in sizes (small to large) and scale workers automatically.
- Airflow provider packages cover Glue, EMR, Athena, Redshift, Lambda, Step Functions and more.
- You pay per environment-hour, even when idle, so it's expensive for a handful of DAGs.
- Runs in your VPC; access to the Airflow UI is controlled through IAM.

## AWS Step Functions

- Each step can call 200+ AWS services directly (Glue `StartJobRun`, EMR steps, Athena queries, Lambda, ECS tasks) and wait for them to finish.
- Built-in retries, catch blocks, parallel branches, and `Map` states for fan-out over many files (Distributed Map handles millions of items from S3).
- Standard workflows run up to a year; Express workflows are for high-volume, short runs.
- See [Step Functions](../07-Application-Integration-Messaging/03-StepFunction.md).

## Glue workflows

- Combine triggers (scheduled, on-demand, conditional on job state, or on EventBridge events) with jobs and crawlers into a DAG.
- Fine for simple Glue-only pipelines; limited once you need non-Glue steps, branching logic or backfills.

## AWS Data Pipeline

:::note
AWS Data Pipeline is in maintenance mode. It has been closed to new customers since July 25, 2024, and no new features are planned. AWS recommends migrating to Glue, Step Functions or MWAA.
:::

It defined data-driven workflows (data nodes, activities, schedules) that ran on EC2 or EMR resources it launched for you.

## How to choose

- A few Glue jobs on a schedule: **Glue triggers** or **EventBridge Scheduler**.
- Event-driven, AWS-only, serverless, pay per use: **Step Functions**.
- Dozens of interdependent pipelines, backfills, an existing Airflow codebase, or a need to run the same DAGs outside AWS: **MWAA**.
