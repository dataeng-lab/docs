# Application integration

Services that connect applications and trigger work: events, workflows, task queues and schedules. For streaming data use [Pub/Sub](./06-Analytics/01-pubsub.md); for data pipelines with many dependent tasks use [Composer (Managed Airflow)](./06-Analytics/04-composer.md).

## Which one?

| Need | Service |
|---|---|
| Fan out messages or events to many consumers, buffer a stream | Pub/Sub |
| React to something happening in Google Cloud (file uploaded, table created) | Eventarc |
| Call a few APIs in sequence with retries, conditions and waits | Workflows |
| Hand individual units of work to an HTTP endpoint at a controlled rate | Cloud Tasks |
| Run something on a cron schedule | Cloud Scheduler |
| Orchestrate data pipelines with complex dependencies, backfills and many operators | Composer (Managed Airflow) |
| Publish and secure APIs | API Gateway or Apigee |

## Eventarc

- Routes events to **Cloud Run**, **Cloud Run functions**, **Workflows** and GKE services.
- Event sources:
  - **Direct events** from some services (Cloud Storage object finalized, Pub/Sub messages, Firestore changes).
  - **Cloud Audit Logs** events for almost any Google Cloud API call (for example `google.cloud.bigquery.v2.JobService.InsertJob`).
  - Third-party providers.
- Events use the **CloudEvents** format. A trigger filters on event type and attributes.
- Uses Pub/Sub under the hood for delivery and retries.
- **Eventarc Advanced** adds a central message bus with routing, filtering and transformation across many sources and destinations.

## Workflows

- Serverless orchestration of HTTP calls and Google Cloud APIs, written in **YAML or JSON**.
- Steps, conditions, loops, parallel branches, retries with backoff, error handling, and waiting for callbacks.
- Built-in connectors call Google services (BigQuery, Cloud Run jobs, Dataflow) without writing auth code.
- Billed per step; a workflow execution can run for up to a year.
- Good for "run this Cloud Run job, then load the result into BigQuery, then notify". For large DAGs with backfills, Airflow is the better fit.

```yaml
main:
  steps:
    - runQuery:
        call: googleapis.bigquery.v2.jobs.query
        args:
          projectId: my-project
          body:
            query: "SELECT COUNT(*) AS n FROM `my-project.sales.orders`"
            useLegacySql: false
        result: queryResult
    - done:
        return: ${queryResult.rows[0].f[0].v}
```

## Cloud Tasks

- A queue of individual tasks, each one an HTTP request to a target (Cloud Run, App Engine or any HTTP endpoint).
- You control the **dispatch rate**, concurrency and **retry policy** per queue, and can schedule a task for later.
- Use it when the producer decides exactly which handler runs and you need to protect a downstream service from bursts. Pub/Sub is for broadcasting to independent subscribers.

## Cloud Scheduler

- Managed cron: runs jobs on a unix-cron schedule with a time zone.
- Targets: HTTP endpoints, Pub/Sub topics, App Engine. Can authenticate with OIDC or OAuth tokens using a service account.
- Common pattern: Scheduler triggers a Workflow or a Cloud Run job every night.

## API Gateway and Apigee

| | API Gateway | Apigee |
|---|---|---|
| For | Exposing serverless backends (Cloud Run, functions) behind a managed gateway | Full API management for many teams and external partners |
| Definition | OpenAPI spec | Proxies with policies |
| Features | Auth (API keys, JWT), quotas, monitoring | Rate limiting, transformation, monetization, developer portal, analytics, hybrid deployment |
| Cost | Pay per call | Subscription or pay-as-you-go, much higher |

## Application Integration

A low-code integration platform (iPaaS) with connectors to SaaS and on-prem systems, built on the same technology as Apigee Integration.
