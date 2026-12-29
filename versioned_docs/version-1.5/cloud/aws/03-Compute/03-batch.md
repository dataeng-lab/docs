# AWS Batch

AWS Batch runs containerized batch jobs at any scale. You submit jobs to a queue, and Batch provisions the right compute, runs the jobs in order, and scales back to zero when the queue is empty. Use it for long-running or heavy jobs that don't fit in Lambda and don't need a Spark cluster.

## Concepts

- **Job**: one unit of work, a container that runs a command and exits.
- **Job definition**: the template for a job: container image, vCPU and memory, IAM role, environment variables, retry strategy and timeout.
- **Job queue**: where jobs wait. Queues have priorities and are linked to one or more compute environments.
- **Compute environment**: the capacity that runs the jobs.
  - **Managed**: Batch picks and scales instances (EC2 On-Demand, EC2 Spot, Fargate, Fargate Spot, or EKS) within the min and max vCPUs you set.
  - **Unmanaged**: you manage the instances yourself.
- **Scheduling policies**: fair-share scheduling between users or teams on the same queue.

## Job types

- **Single job**: one container.
- **Array job**: the same job run N times (up to 10,000). Each child gets an `AWS_BATCH_JOB_ARRAY_INDEX` variable, so it can pick its own slice of the input, for example one file per index.
- **Job dependencies**: a job starts only after other jobs (or specific array children) finish, which gives simple pipelines.
- **Multi-node parallel**: one job spread over several EC2 instances that talk to each other (MPI, distributed training).

For multi-step workflows with branching, orchestrate Batch jobs from Step Functions or Airflow.

## Batch vs Lambda vs Glue

| | Lambda | Batch | Glue |
|---|---|---|---|
| Max run time | 15 min | No limit | Up to 48 h by default (configurable) |
| Unit of work | Function | Any container | Spark, Ray or Python shell job |
| Scaling | Per request | Per job, on EC2, Spot or Fargate | DPUs per job |
| Use it for | Small event-driven steps | Heavy or long jobs in any language, GPU work, simulations | Distributed ETL on data lake tables |

## Tips

- Use **Spot** in managed compute environments for big cost savings, and set a retry strategy so interrupted jobs restart.
- Keep the job definition generic and pass the input through parameters or the array index.
- Logs go to CloudWatch Logs, under `/aws/batch/job` by default.
