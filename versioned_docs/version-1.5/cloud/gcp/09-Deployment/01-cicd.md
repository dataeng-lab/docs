# CI/CD: Cloud Build, Artifact Registry, Cloud Deploy

Google's managed services for building, storing and releasing software. A typical setup: code in GitHub, Cloud Build builds and tests on each push, images and packages go to Artifact Registry, and Cloud Deploy promotes releases from dev to prod.

## Cloud Build

- Runs builds as a sequence of **steps**, each in its own container, defined in `cloudbuild.yaml`.
- **Triggers** start builds on pushes, pull requests or tags in GitHub, GitLab or Bitbucket, on Pub/Sub messages, on webhooks, or manually.
- Runs as a **service account** you choose; give it only the roles the build needs (push to Artifact Registry, deploy to Cloud Run).
- **Private pools** run builds on dedicated workers inside your VPC network, to reach private resources.
- Billed per build minute, with a free daily allowance on the default machine type.

Example: build an image, push it, deploy it to Cloud Run.

```yaml
steps:
  - name: gcr.io/cloud-builders/docker
    args: ["build", "-t", "europe-west1-docker.pkg.dev/$PROJECT_ID/apps/orders:$SHORT_SHA", "."]
  - name: gcr.io/cloud-builders/docker
    args: ["push", "europe-west1-docker.pkg.dev/$PROJECT_ID/apps/orders:$SHORT_SHA"]
  - name: gcr.io/google.com/cloudsdktool/cloud-sdk
    entrypoint: gcloud
    args: ["run", "deploy", "orders", "--image", "europe-west1-docker.pkg.dev/$PROJECT_ID/apps/orders:$SHORT_SHA", "--region", "europe-west1"]
images:
  - europe-west1-docker.pkg.dev/$PROJECT_ID/apps/orders:$SHORT_SHA
```

## Artifact Registry

- Stores container images and language packages in **repositories**: Docker, Maven, npm, Python, Go, apt, yum, Helm charts and more.
- Repository modes:
  - **Standard:** you push artifacts to it.
  - **Remote:** a caching proxy for an upstream such as Docker Hub, Maven Central or PyPI.
  - **Virtual:** a single endpoint in front of several standard and remote repositories.
- Regional or multi-regional; IAM per repository.
- **Vulnerability scanning** of images (Artifact Analysis), and cleanup policies to delete old versions.
- Image paths look like `REGION-docker.pkg.dev/PROJECT/REPOSITORY/IMAGE:TAG`.

:::note
Container Registry (`gcr.io`) was shut down in 2025: writes stopped on March 18 and reads on May 20. Artifact Registry replaces it, and can serve `gcr.io` domains for projects that migrated.
:::

## Cloud Deploy

- Managed continuous delivery to **GKE**, **Cloud Run** and GKE Enterprise clusters.
- A **delivery pipeline** lists the **targets** in order (dev → staging → prod). A **release** is rendered once and **promoted** from target to target.
- **Approvals** before sensitive targets, **rollbacks** to a previous release, canary and blue/green deployment strategies, and deploy verification.
- Rendering uses Skaffold, with Kubernetes manifests, Helm or Kustomize for GKE and service YAML for Cloud Run.

## Source code

:::note
Cloud Source Repositories is end of sale: new customers can't use it, and Google will announce a shutdown date at least a year ahead. Use GitHub, GitLab or Bitbucket with Cloud Build triggers, or Secure Source Manager for a Google-hosted Git service.
:::
