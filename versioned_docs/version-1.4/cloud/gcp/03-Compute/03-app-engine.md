# App Engine

App Engine is Google Cloud's original PaaS: you deploy application code and Google runs, scales and load-balances it. It still works well for existing apps, but Google now steers new projects to [Cloud Run](./02-cloud-run.md), which covers the same use cases with containers.

## Standard and flexible environments

| | Standard | Flexible |
|---|---|---|
| Runs on | Sandboxed language runtimes (Python, Java, Node.js, Go, PHP, Ruby) | Docker containers on Compute Engine VMs |
| Scaling | Fast, scales to zero | Slower (minutes), at least one instance always running |
| Custom libraries and binaries | Limited to what the runtime supports | Anything you can put in a container |
| Pricing | Per instance-hour, with a free tier | Per VM resources |
| Best for | Spiky web traffic, low cost when idle | Apps that need custom runtimes or system packages |

## Structure

- One App Engine **application** per project. Its region is chosen once and can't be changed.
- An application has **services** (formerly called modules), for example `default`, `api`, `worker`.
- Each deploy creates a **version** of a service. **Traffic splitting** sends a share of traffic to a version, by IP, cookie or randomly.
- Configuration lives in `app.yaml` (runtime, scaling, handlers). `dispatch.yaml` routes URLs to services.

## Gotchas

- The fixed region per project is a common surprise. Pick it carefully.
- Old versions keep running (and costing money on flexible) until you stop or delete them.
- Bundled legacy services (Memcache, Task Queues, Datastore APIs) tie the app to App Engine. Use Memorystore, Cloud Tasks and Firestore instead.
