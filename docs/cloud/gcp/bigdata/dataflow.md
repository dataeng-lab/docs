# Dataflow

- Fully managed service for executing Apache Beam pipelines within GCP
- Allows code optimization
- Dynamic workload rebalancing (straggler problem)
- Autoscaling (more or fewer workers)
- Is serverless and NoOps
- Designed to be low maintenance
- Pipelines are regional
- Integrates with other tools like BigQuery and Pub/Sub using connectors
- Best practices:
  - Handle errors
    - Gracefully catch errors using **Try-Catch** blocks
    - Output errors to a **PCollection** and set the collector for later analysis
    - Think about it as **recycling** the **bad** data
  - **How to update existing code?**
- Window
  - Global
  - Fixed
  - Sliding
  - Session

## IAM

- Three checks are performed when a job is submitted to Dataflow
  - User role with IAM
    - Dataflow Viewer
    - Dataflow Developer
    - Dataflow Admin
  - Dataflow Service Account
    - Interacts between your project and Dataflow
    - Used for user creation and monitoring
    - Assigned the Dataflow Service Agent role
  - Controller Service Account
    - Used by the workers to access resources needed by the pipeline

## Quota

- CPU quota
  - Is the total number of virtual CPUs across all of your VM instances in a region or a zone
- IP address:
  - Quota limits the number of VMs that can be launched with an external IP address for each region in your project
- Persistent disk

## Security

- Data locality
- Shared VPC
- Private IPs
- CMEK

## Beam best practices

- Use schemas
- Handling unprocessed data
- Error handling
- AutoValue code generation
- JSON data handling
- Utilize DoFn functions
- Pipeline optimizes
