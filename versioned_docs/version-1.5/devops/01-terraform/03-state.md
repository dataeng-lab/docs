---
title: State
---

# State

Terraform records what it manages in a **state** file. The state links each resource in your code to a real object:
`aws_s3_bucket.raw` is the bucket `my-company-raw-data`. Without it, Terraform wouldn't know what it already
created.

By default the state is a local file, `terraform.tfstate`, with the previous version in
`terraform.tfstate.backup`. That's fine for learning alone. For anything shared, use a remote backend.

:::danger State contains secrets
Resource attributes are stored in plain text, including generated passwords and private keys. Never commit a state
file or a saved plan to Git, even in a private repository. Restrict who can read the backend.
:::

## Remote state

A **backend** stores the state somewhere the whole team can reach, which solves three problems:

- everyone works from the latest version,
- **locking** stops two people from applying at the same time,
- the file is encrypted, versioned and access-controlled.

On AWS, with an S3 bucket:

```hcl
terraform {
  backend "s3" {
    bucket       = "my-company-tfstate"
    key          = "data-platform/prod/terraform.tfstate"
    region       = "eu-west-3"
    encrypt      = true
    use_lockfile = true
  }
}
```

`use_lockfile` locks with a file in the same bucket. Older configurations use a DynamoDB table
(`dynamodb_table`), which is now deprecated.

On Azure:

```hcl
terraform {
  backend "azurerm" {
    resource_group_name  = "rg-tfstate"
    storage_account_name = "mycompanytfstate"
    container_name       = "tfstate"
    key                  = "data-platform/prod.tfstate"
    use_azuread_auth     = true
  }
}
```

For Google Cloud Storage, see
[Terraform on Google Cloud](../../cloud/gcp/09-Deployment/00-terraform.md#remote-state-in-cloud-storage).

Whatever the backend:

- Turn on **versioning** on the bucket, so you can go back after a bad write.
- Create the state bucket separately. It can't be managed by the configuration that stores its state in it.
- Don't put credentials in the `backend` block. It can't use variables, so they would end up in Git.

## Split the state

One state for everything makes plans slow and mistakes expensive. Split by **environment** (dev, prod) and by
**pace of change** (the network rarely changes, the pipelines change daily):

```text
infra/
├── modules/            shared building blocks
├── dev/
│   ├── network/        its own state
│   └── data-platform/  its own state
└── prod/
    ├── network/
    └── data-platform/
```

To use a value from another state, look the resource up with a data source, or read its outputs with
`terraform_remote_state`. The second option needs read access to the whole other state, secrets included.

**Workspaces** keep several states for the same code. They suit short-lived copies, such as one per pull request.
For dev and prod, separate directories are safer: it's too easy to apply in the wrong workspace.

## Drift

**Drift** is when someone changes a resource outside Terraform, for example in the console. The next plan shows
it, because Terraform reads the real settings before comparing.

```bash
terraform plan -refresh-only     # show what changed outside Terraform
terraform apply -refresh-only    # accept those changes into the state
```

After that, either update the code to match, or run a normal apply to put the resource back as the code says. The
older `terraform refresh` command updates the state without showing you anything first, so avoid it.

## Working on the state

Never edit the file by hand. Use the commands, or better, the `moved`, `import` and `removed` blocks, which go
through review like any other change.

| Command | Use |
|---|---|
| `terraform state list` | List managed resources |
| `terraform state show aws_s3_bucket.raw` | Show the attributes of one resource |
| `terraform state mv A B` | Rename without recreating |
| `terraform state rm A` | Stop managing a resource without deleting it |
| `terraform force-unlock LOCK_ID` | Remove a lock left by a crashed run. First check that nobody is applying |

## If a state file was committed

1. Treat every secret in it as leaked: rotate the passwords, keys and tokens.
2. Move the state to a remote backend and add the files to `.gitignore`.
3. Remove them from the Git history (`git filter-repo`). Do this last, because others may already have a copy.
