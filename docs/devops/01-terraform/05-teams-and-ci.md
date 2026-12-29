---
title: Teams, CI and Secrets
---

# Teams, CI and Secrets

On your own, you can run Terraform from a laptop. In a team, three questions come up: who applies, what checks a
change first, and where the credentials live.

## The life of an infrastructure

| Phase | What happens | With Terraform |
|---|---|---|
| **Day 0** | Plan and design | Choose accounts, regions, network ranges, how to split the state |
| **Day 1** | Build | Write modules, create the first environments |
| **Day 2** | Run and maintain | Upgrade providers, detect drift, resize, clean up |

Day 2 lasts the longest, so automate for it.

## Changes go through a pipeline

1. On a **pull request**: format, validate, scan, then `plan`. The reviewer reads the plan, not only the code.
2. On **merge**: `apply` the reviewed plan, with a manual approval for production.
3. On a **schedule**: run a plan to detect drift.

```yaml title=".github/workflows/terraform.yml"
name: terraform
on:
  pull_request:
    paths: ["infra/**"]

permissions:
  id-token: write      # needed to log in to the cloud through OIDC
  contents: read

jobs:
  plan:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: infra/dev
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ vars.TERRAFORM_PLAN_ROLE_ARN }}
          aws-region: eu-west-3
      - run: terraform fmt -check -recursive
      - run: terraform init -input=false
      - run: terraform validate
      - run: terraform plan -input=false
```

There's no cloud key in this workflow. GitHub gets a short-lived token for the role through **OIDC**, so there's
nothing to leak or rotate. Give the plan job a read-only role, and keep the role that can apply for the protected
branch.

Useful checks to add: **tflint** for provider-specific mistakes, and **Trivy** or **Checkov** for insecure settings
such as a public bucket or a port open to the internet.

**HCP Terraform** (formerly Terraform Cloud) provides this as a service: remote state, runs triggered by Git,
approvals and policies. **Atlantis** is a self-hosted alternative that works through pull request comments.

## Credentials

In order of preference:

1. **A workload identity**: an IAM role, a managed identity, or OIDC federation from CI. No secret to store.
2. **A short-lived login** for people: `aws sso login`, `az login`, `gcloud auth application-default login`.
3. **Static keys in environment variables**, when nothing else works.

Never write them in a `provider` block or a `.tfvars` file:

```hcl
# Don't do this: the keys end up in Git, and stay in its history after you delete them
provider "aws" {
  access_key = var.aws_access_key
  secret_key = var.aws_secret_key
}
```

## Secrets {#secrets}

Resources sometimes need a secret, such as a database password. The problem is that Terraform stores resource
attributes in the state in plain text, including those marked `sensitive` and those read through a data source.

**Best: let the platform create it.** Terraform never sees the value:

```hcl
resource "aws_db_instance" "metadata" {
  # ...
  username                    = "airflow"
  manage_master_user_password = true   # AWS generates it and stores it in Secrets Manager
}
```

**Otherwise, use ephemeral values** (Terraform 1.11 or later). An `ephemeral` block reads a secret without saving
it, and **write-only** arguments pass it on without recording it:

```hcl
ephemeral "aws_secretsmanager_secret_version" "db" {
  secret_id = "prod/airflow/db"
}

resource "aws_db_instance" "metadata" {
  # ...
  password_wo         = ephemeral.aws_secretsmanager_secret_version.db.secret_string
  password_wo_version = 1   # increase it to send a new password
}
```

**A data source works everywhere**, for example with Azure Key Vault, but the value lands in the state:

```hcl
data "azurerm_key_vault" "platform" {
  name                = "kv-data-platform"
  resource_group_name = "rg-security"
}

data "azurerm_key_vault_secret" "db_password" {
  name         = "airflow-db-password"
  key_vault_id = data.azurerm_key_vault.platform.id
}
```

If you do this, protect the state like the secret itself.

For the wider picture, see
[Secrets management](../../security/05-secrets-management/01-secrets-management.md).

## If a key was committed

1. **Deactivate it now**, before cleaning anything. Bots find keys in public repositories within minutes.
2. Check the audit log (CloudTrail on AWS) for what it was used for.
3. Remove it from the history with `git filter-repo`, then force-push. Deleting it in a new commit isn't enough.
4. Turn on secret scanning with push protection, and add `gitleaks` as a pre-commit hook.
