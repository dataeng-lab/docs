---
title: Introduction
---

# Introduction to Terraform

**Terraform** creates, changes and deletes infrastructure from configuration files. You declare the resources you
want in **HCL** (HashiCorp Configuration Language), and Terraform calls the cloud provider's API to make them
exist.

- **Declarative.** You describe the result, not the steps.
- **One workflow for many platforms.** AWS, Azure, Google Cloud, Kubernetes, GitHub, Vault and many others are
  available through plugins called **providers**. The syntax is shared, but each provider has its own resources:
  an AWS configuration can't be applied to Azure.
- **Reviewable.** You see the changes before they happen.

:::note
Since 2023, Terraform is distributed under the Business Source License. **OpenTofu** is the open-source fork, and
most of what these pages say applies to both.
:::

## The workflow

![Terraform workflow: init prepares the configuration, plan compares the configuration, the state and the real infrastructure, someone reviews the plan, then apply calls the cloud provider API and updates the state](./img/terraform-workflow.excalidraw.svg)

1. **Write** the configuration in `.tf` files.
2. **`terraform init`** downloads the providers and modules into `.terraform/`, and connects to the backend that
   stores the state.
3. **`terraform plan`** shows what would be created, changed or destroyed.
4. **`terraform apply`** makes the changes and records the result in the [state](./03-state.md).
5. **`terraform destroy`** removes everything the configuration manages, once you no longer need it.

## A first configuration

```hcl
terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "eu-west-3"
}

resource "aws_s3_bucket" "raw" {
  bucket = "my-company-raw-data"

  tags = {
    environment = "dev"
    team        = "data"
  }
}
```

The provider block holds no credentials. Terraform finds them the way the AWS CLI does: environment variables, an
SSO profile, or the role of the machine it runs on.

```bash
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

Applying a saved plan guarantees that what runs is exactly what was reviewed.

## Commands

| Command | What it does |
|---|---|
| `terraform init` | Prepares the directory. Run it again after changing providers, modules or the backend |
| `terraform fmt -recursive` | Formats all files. `-check` only reports, which suits CI |
| `terraform validate` | Checks syntax and references without calling any cloud API |
| `terraform plan` | Shows the changes |
| `terraform apply` | Applies them, after asking for confirmation |
| `terraform output` | Prints output values from the state |
| `terraform show` | Prints the state or a saved plan |
| `terraform destroy` | Deletes everything the configuration manages |

`-auto-approve` skips the confirmation. Keep it for pipelines where the plan has already been reviewed.

## Reading a plan

Look at the symbols and the last line before approving:

| Symbol | Meaning |
|---|---|
| `+` | Create |
| `~` | Change in place |
| `-` | Destroy |
| `-/+` | Destroy, then create again |

A replacement (`-/+`) of a database or a bucket means losing its data. For resources that must never go away, add
`prevent_destroy`, and Terraform refuses any plan that would delete them:

```hcl
resource "aws_db_instance" "metadata" {
  # ...
  lifecycle {
    prevent_destroy = true
  }
}
```

## Which files to commit

| File | Commit? | Why |
|---|---|---|
| `*.tf` | Yes | The configuration |
| `.terraform.lock.hcl` | Yes | Locks provider versions and checksums, so everyone runs the same ones |
| `.terraform/` | No | Downloaded plugins |
| `*.tfstate`, `*.tfstate.*` | **No** | Can contain secrets in plain text |
| `*.tfplan` | **No** | Same |
| `*.tfvars` | Only without secrets | Often holds passwords and account details |

```text title=".gitignore"
.terraform/
*.tfstate
*.tfstate.*
*.tfplan
*.auto.tfvars
secrets.tfvars
```

## Install

On macOS with Homebrew:

```bash
brew tap hashicorp/tap
brew install hashicorp/tap/terraform
terraform version
```

For Linux and Windows, use the packages listed on the
[HashiCorp install page](https://developer.hashicorp.com/terraform/install). If your projects need different
versions, a version manager such as `tfenv` switches between them.
