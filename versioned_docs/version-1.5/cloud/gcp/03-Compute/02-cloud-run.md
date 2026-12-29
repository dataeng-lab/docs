# Cloud Run

Cloud Run runs containers without servers or clusters to manage. You give it an image (or source code), and it starts instances when requests or jobs arrive and scales back to zero when idle. It's the default choice on Google Cloud for stateless APIs, web apps, event handlers and batch jobs.

## Resource types

- **Services:** respond to HTTP requests (and gRPC, WebSockets). Each service gets an HTTPS URL. Instances scale with traffic, down to zero.
- **Jobs:** run containers to completion, for batch work. A job can run many tasks in parallel, each with its own index, and retries failed tasks.
- **Functions:** deploy a single function from source; Cloud Run builds the container for you.
- **Worker pools:** always-on instances that don't receive requests, for pull-based work such as consuming a queue.

:::note
Cloud Functions became **Cloud Run functions** in August 2024. Functions created as "2nd gen" already ran on Cloud Run. 1st gen functions still run, but new functions should use Cloud Run.
:::

## How services scale

- **Concurrency:** one instance handles several requests at once, 80 by default (configurable up to 1,000). Set it to 1 for code that isn't thread-safe.
- **Request timeout:** 5 minutes by default, up to 60 minutes.
- **Min instances** keep instances warm to avoid cold starts (billed while idle). **Max instances** cap scaling, useful to protect a database.
- **CPU allocation:**
  - Request-based billing (default): CPU is only allocated while a request is being handled. Background work after the response is throttled.
  - Instance-based billing (CPU always allocated): you pay for the whole instance lifetime, and background threads keep running.
- GPUs (NVIDIA L4) can be attached for inference workloads.

## Triggers

- HTTP requests directly to the service URL.
- **Eventarc** routes events to services and functions: Cloud Storage object changes, Pub/Sub messages, audit log events from many Google Cloud services.
- **Pub/Sub push subscriptions** to a service URL.
- **Cloud Scheduler** for cron-style calls; jobs can also run on a schedule.

## Networking

- **Ingress settings:** all traffic, internal only, or internal plus traffic from a Cloud Load Balancer.
- **Egress to a VPC** (for Cloud SQL private IP, Memorystore, internal services):
  - **Direct VPC egress:** instances get IPs in your subnet. Recommended; no extra resource to manage.
  - **Serverless VPC Access connector:** the older option, runs small VMs you pay for.
- Put a global external Application Load Balancer in front for custom domains, Cloud Armor and Cloud CDN, using a serverless NEG.

## Security

- Services are private by default: callers need the **Cloud Run Invoker** role. Allow unauthenticated access only for public endpoints.
- Service-to-service calls use ID tokens from the calling service's identity.
- **IAP** can protect services for user access with Google identities.
- Each service runs as a service account. Give it only the roles it needs.

## Deploying

```bash
# From source: Buildpacks (or your Dockerfile) build the image for you
gcloud run deploy my-api --source . --region=europe-west1

# From an image in Artifact Registry
gcloud run deploy my-api \
  --image=europe-west1-docker.pkg.dev/my-project/apps/my-api:1.4 \
  --region=europe-west1 --no-allow-unauthenticated

# Send 10% of traffic to the latest revision
gcloud run services update-traffic my-api --to-revisions=LATEST=10
```

- Every deploy creates an immutable **revision**. Split traffic between revisions for canary releases, and tag revisions to test them on their own URL.

## Choosing compute

| | Cloud Run | GKE | Compute Engine | App Engine |
|---|---|---|---|---|
| Unit | Container | Pods on a cluster | VM | App code |
| Scale to zero | Yes | No (Autopilot bills per pod, but the cluster stays) | No | Standard env only |
| You manage | Nothing below the container | Kubernetes objects (and nodes on Standard) | OS and everything above | Code and config |
| Best for | Stateless services, event handlers, batch jobs | Complex platforms, stateful sets, custom controllers | Legacy software, full control, special hardware | Existing App Engine apps |

## When not to use it

- Workloads that need local persistent disk or long-lived state on the instance.
- Protocols other than HTTP(S), gRPC and WebSockets for inbound traffic.
- Very steady, high load where committed VMs or GKE nodes would be cheaper.
