---
title: Examples on Azure and Google Cloud
---

# Terraform Examples on Azure and Google Cloud

The workflow is the same as on AWS. What changes is the provider, the authentication, and the resource names.

## Azure: a storage account for a data lake

```hcl
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

resource "azurerm_resource_group" "data" {
  name     = "rg-data-dev"
  location = "West Europe"
}

resource "azurerm_storage_account" "lake" {
  name                     = "mycompanylakedev"
  resource_group_name      = azurerm_resource_group.data.name
  location                 = azurerm_resource_group.data.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  is_hns_enabled           = true
}
```

- Every Azure resource belongs to a **resource group**. Deleting the group deletes everything in it.
- Storage account names are unique across all of Azure: 3 to 24 lowercase letters and digits, no dashes.
- `is_hns_enabled` turns on the hierarchical namespace, which makes it a Data Lake Storage Gen2 account. It can't
  be turned off later.
- `LRS` keeps three copies in one data centre. Use `ZRS` or `GRS` for data you can't recreate.

Log in with `az login`, or use a managed identity or OIDC in CI. For Azure's own templates, see
[ARM and Bicep](../../cloud/azure/09-Deployment/00-arm-bicep.md).

## Google Cloud: before the first apply

1. Create a project and link a billing account.
2. Log in with `gcloud auth application-default login`. You don't need a service account key file.
3. Enable the APIs you'll use. You can do it in Terraform:

```hcl
resource "google_project_service" "apis" {
  for_each = toset([
    "cloudresourcemanager.googleapis.com",
    "compute.googleapis.com",
    "storage.googleapis.com",
    "dataproc.googleapis.com",
  ])
  service            = each.key
  disable_on_destroy = false
}
```

Remote state, provider settings and a bucket example are in
[Terraform on Google Cloud](../../cloud/gcp/09-Deployment/00-terraform.md).

## Google Cloud: a network and a VM

```hcl
resource "google_compute_network" "main" {
  name                    = "data-vpc"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "main" {
  name          = "data-subnet"
  ip_cidr_range = "10.0.0.0/24"
  region        = var.region
  network       = google_compute_network.main.id
}

resource "google_compute_instance" "vm" {
  name         = "bastion"
  machine_type = "e2-micro"
  zone         = var.zone

  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-12"
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.main.id
    # No access_config block: the VM gets no public IP address
  }

  metadata = {
    enable-oslogin = "TRUE"
  }
}
```

With **OS Login**, SSH access is managed through IAM, so there's no public key to put in the configuration.
Connect through Identity-Aware Proxy, after allowing its range (`35.235.240.0/20`) to reach port 22 in a firewall
rule:

```bash
gcloud compute ssh bastion --zone=europe-west1-b --tunnel-through-iap
```

## Google Cloud: a Dataproc cluster

```hcl
resource "google_service_account" "dataproc" {
  account_id   = "dataproc-worker"
  display_name = "Dataproc cluster"
}

resource "google_project_iam_member" "dataproc_worker" {
  project = var.project_id
  role    = "roles/dataproc.worker"
  member  = "serviceAccount:${google_service_account.dataproc.email}"
}

resource "google_dataproc_cluster" "spark" {
  name                          = "spark-dev"
  region                        = var.region
  graceful_decommission_timeout = "120s"

  cluster_config {
    master_config {
      num_instances = 1
      machine_type  = "n2-standard-4"
      disk_config {
        boot_disk_size_gb = 100
      }
    }

    worker_config {
      num_instances = 2
      machine_type  = "n2-standard-4"
      disk_config {
        boot_disk_size_gb = 100
      }
    }

    software_config {
      image_version = "2.2-debian12"
    }

    gce_cluster_config {
      subnetwork             = google_compute_subnetwork.main.id
      internal_ip_only       = true
      service_account        = google_service_account.dataproc.email
      service_account_scopes = ["cloud-platform"]
    }

    # Delete the cluster after an hour without jobs
    lifecycle_config {
      idle_delete_ttl = "3600s"
    }
  }

  depends_on = [google_project_iam_member.dataproc_worker]
}
```

- **Give the cluster its own service account** with only the roles it needs, instead of the default Compute Engine
  account.
- `internal_ip_only` needs Private Google Access on the subnet (`private_ip_google_access = true`), so that nodes
  can reach Cloud Storage without a public address.
- `graceful_decommission_timeout` lets running tasks finish before a node is removed.
- With `idle_delete_ttl`, the cluster disappears outside Terraform and the next plan wants to create it again. For
  clusters that live as long as one job, let the orchestrator create them and keep only the permanent resources in
  Terraform.
