---
title: Language
---

# The Terraform Language

A Terraform configuration is a set of blocks in `.tf` files. Terraform reads every `.tf` file in the directory as
one configuration, so file names are only for people. The usual layout is `main.tf`, `variables.tf`, `outputs.tf`,
`providers.tf` and `terraform.tf`.

## Blocks

| Block | Purpose | Referenced as |
|---|---|---|
| `resource` | Something Terraform creates and manages | `aws_s3_bucket.raw.arn` |
| `data` | Something that already exists and is only read | `data.aws_vpc.main.id` |
| `variable` | An input | `var.region` |
| `locals` | A named expression, to avoid repetition | `local.common_tags` |
| `output` | A value shown after apply or passed to a parent module | `module.network.vpc_id` |
| `module` | A reusable group of resources | `module.network` |

When one resource refers to another, Terraform learns the order from the reference. Use `depends_on` only when
the dependency is real but no attribute shows it, such as an IAM policy that has to exist before a cluster.

## Variables

```hcl
variable "region" {
  type        = string
  description = "AWS region for all resources"
  default     = "eu-west-3"
}

variable "vpc_cidr" {
  type        = string
  description = "CIDR range of the VPC"

  validation {
    condition     = can(cidrhost(var.vpc_cidr, 0))
    error_message = "vpc_cidr must be a valid IPv4 CIDR range."
  }
}

variable "db_password" {
  type        = string
  description = "Password of the metadata database"
  sensitive   = true
}
```

`sensitive = true` hides the value in the plan output. It does **not** keep it out of the state (see
[Secrets](./05-teams-and-ci.md#secrets)).

### Types

- **Primitive:** `string`, `number`, `bool`
- **Collections**, where all elements have the same type: `list(string)`, `set(string)`, `map(string)`
- **Structural**, with a type for each element: `object({ name = string, size = number })`,
  `tuple([string, number])`
- **`any`** accepts everything. Avoid it, because errors then appear far from their cause.
- **`null`** means "not set", so the provider's default applies.

### Giving values

When the same variable is set in several places, the one lowest in this list wins:

1. The `default` in the variable block
2. Environment variables: `TF_VAR_region=eu-west-1`
3. `terraform.tfvars`, then `terraform.tfvars.json`
4. `*.auto.tfvars` and `*.auto.tfvars.json`, in alphabetical order
5. `-var` and `-var-file` on the command line

A common setup is one file per environment: `terraform plan -var-file=env/prod.tfvars`.

## Locals and outputs

```hcl
locals {
  name_prefix = "${var.project}-${var.environment}"

  common_tags = {
    project     = var.project
    environment = var.environment
    managed_by  = "terraform"
  }
}

output "alb_url" {
  description = "Public URL of the load balancer"
  value       = "http://${aws_lb.web.dns_name}"
}
```

## Repeating resources

**`for_each`** creates one resource per element of a map or set, identified by its key:

```hcl
resource "aws_s3_bucket" "layer" {
  for_each = toset(["raw", "silver", "gold"])
  bucket   = "${local.name_prefix}-${each.key}"
}

# aws_s3_bucket.layer["raw"], aws_s3_bucket.layer["silver"], ...
```

**`count`** creates a number of copies, identified by their position:

```hcl
resource "aws_instance" "web" {
  count     = var.instance_count
  subnet_id = module.vpc.public_subnets[count.index % length(module.vpc.public_subnets)]
  # ...
}
```

Prefer `for_each` for anything with a name. With `count`, removing the first element of a list shifts all the
others, and Terraform wants to recreate them. `count` is a good fit for on/off switches:
`count = var.enable_logs ? 1 : 0`.

**`dynamic`** blocks repeat a nested block inside one resource:

```hcl
resource "aws_security_group" "web" {
  name   = "${local.name_prefix}-web"
  vpc_id = module.vpc.vpc_id

  dynamic "ingress" {
    for_each = toset(var.open_ports)
    content {
      from_port   = ingress.value
      to_port     = ingress.value
      protocol    = "tcp"
      cidr_blocks = [var.vpc_cidr]
    }
  }
}
```

## Expressions and functions

```hcl
locals {
  # One /24 subnet per availability zone, computed from the VPC range
  subnets = [for i in range(3) : cidrsubnet(var.vpc_cidr, 8, i)]

  # Transform a map
  upper_tags = { for k, v in local.common_tags : k => upper(v) }

  # Combine maps: the last one wins
  tags = merge(local.common_tags, { Name = "${local.name_prefix}-vpc" })

  size = var.environment == "prod" ? "m7g.large" : "t4g.small"
}
```

Functions you'll meet often: `merge`, `lookup`, `length`, `slice`, `cidrsubnet`, `jsonencode`, `templatefile`,
`file`, `try` and `can`. You can't write your own functions in HCL, but providers can supply some. Test
expressions interactively with `terraform console`.

## Moving and importing

Renaming a resource in the code looks to Terraform like "delete one, create another". A `moved` block says it's
the same object:

```hcl
moved {
  from = aws_s3_bucket.raw
  to   = aws_s3_bucket.landing
}
```

An `import` block brings an existing resource under Terraform's control:

```hcl
import {
  to = google_bigquery_dataset.sales
  id = "projects/my-project/datasets/sales"
}
```

Run `terraform plan -generate-config-out=generated.tf` to have Terraform draft the matching resource block, then
review it before applying.
