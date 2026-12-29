# Terraform on Google Cloud

Terraform is the most common way to manage Google Cloud infrastructure as code. You declare **what** you want (a bucket, a dataset, a network) and Terraform works out **how** to get there by comparing the configuration with its state.

This page covers what is specific to Google Cloud. For the language, state and modules, see the [Terraform section](../../../devops/01-terraform/01-introduction.md).

## Why use it

- Resources are **linked by dependencies**: Terraform creates the network before the VM that uses it, and knows what to change when one input changes.
- **Modules** standardize resources (a "data lake bucket" module with your naming, labels, encryption and retention).
- **Variables** keep environment differences (project, region, sizes) out of the code, and validation limits the values allowed.
- `terraform plan` shows the change before you apply it, which makes reviews possible.

## Google provider specifics

- Two providers: `google` (GA features) and `google-beta` (beta features). Pin the provider version.
- **Authentication:** Terraform uses Application Default Credentials. Locally, run `gcloud auth application-default login`. Better: impersonate a deployment service account so humans don't hold broad permissions:

  ```hcl
  provider "google" {
    project                     = var.project_id
    region                      = var.region
    impersonate_service_account = "terraform@my-admin-project.iam.gserviceaccount.com"
  }
  ```

- In CI, use **Workload Identity Federation** (for example from GitHub Actions) instead of a service account key.
- Remember to enable the APIs a configuration needs (`google_project_service`), or the first apply fails.

## Remote state in Cloud Storage

Store state in a GCS bucket so the team shares it. The backend locks the state during a run, so two applies can't run at once.

```hcl
terraform {
  backend "gcs" {
    bucket = "my-org-tfstate"
    prefix = "data-platform/prod"
  }
}
```

- Turn on **object versioning** on the state bucket to recover from a bad write.
- Restrict access to the bucket: state files can contain secrets in plain text.

## Example: a bucket with a variable

```hcl
variable "project_id" {
  type = string
}

variable "region" {
  type    = string
  default = "europe-west1"
}

resource "google_storage_bucket" "raw" {
  name                        = "${var.project_id}-raw"
  project                     = var.project_id
  location                    = var.region
  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      age = 90
    }
    action {
      type          = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }

  labels = {
    env  = "prod"
    team = "data"
  }
}
```

## Related Google tools

- **Infrastructure Manager:** runs Terraform for you as a managed service (plan, apply, state stored by Google, Cloud Build under the hood).
- **Cloud Foundation Fabric** and the **Terraform blueprints** published by Google: ready-made modules and reference setups (landing zones, data platforms).
- **Config Connector:** manage Google Cloud resources as Kubernetes custom resources from a GKE cluster, if your team already works through Kubernetes manifests.

:::note
Deployment Manager, Google's original YAML and Jinja templating tool, reached end of support on March 31, 2026 (with extensions possible until March 31, 2027 at the latest). Google points to Infrastructure Manager, and its DM Convert tool translates Deployment Manager configurations into Terraform.
:::
