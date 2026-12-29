---
title: Modules
---

# Modules

A **module** is a directory of `.tf` files used as one unit. The directory where you run Terraform is the **root
module**, and it can call others. Modules let you write "a bucket the way we do it here" once, with the naming,
tags and encryption already decided.

## Using a module

```hcl
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 6.0"

  name = "${local.name_prefix}-vpc"
  cidr = "10.0.0.0/16"

  azs            = ["eu-west-3a", "eu-west-3b", "eu-west-3c"]
  public_subnets = ["10.0.0.0/24", "10.0.1.0/24", "10.0.2.0/24"]

  enable_nat_gateway = false
  tags               = local.common_tags
}
```

`source` can point to several places:

| Source | Example |
|---|---|
| Local directory | `./modules/data-bucket` |
| Terraform Registry | `terraform-aws-modules/vpc/aws` |
| Git repository, pinned to a tag | `git::https://github.com/my-org/modules.git//data-bucket?ref=v1.2.0` |

Always pin a version (`version` for the registry, `ref` for Git). Otherwise your infrastructure can change because
someone else published a release. Run `terraform init` after adding a module or changing its version.

## Writing one

A module has inputs, resources and outputs:

```text
modules/data-bucket/
├── main.tf
├── variables.tf
├── outputs.tf
└── README.md
```

```hcl title="modules/data-bucket/variables.tf"
variable "name" {
  type        = string
  description = "Bucket name"
}

variable "tags" {
  type        = map(string)
  description = "Tags applied to every resource"
  default     = {}
}
```

```hcl title="modules/data-bucket/main.tf"
resource "aws_s3_bucket" "this" {
  bucket = var.name
  tags   = var.tags
}

resource "aws_s3_bucket_versioning" "this" {
  bucket = aws_s3_bucket.this.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_public_access_block" "this" {
  bucket                  = aws_s3_bucket.this.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Read access for the workloads that need it
data "aws_iam_policy_document" "read" {
  statement {
    actions   = ["s3:ListBucket"]
    resources = [aws_s3_bucket.this.arn]
  }
  statement {
    actions   = ["s3:GetObject"]
    resources = ["${aws_s3_bucket.this.arn}/*"]
  }
}

resource "aws_iam_policy" "read" {
  name   = "${var.name}-read"
  policy = data.aws_iam_policy_document.read.json
  tags   = var.tags
}
```

```hcl title="modules/data-bucket/outputs.tf"
output "bucket_name" {
  value = aws_s3_bucket.this.id
}

output "read_policy_arn" {
  description = "Attach this policy to roles that read the bucket"
  value       = aws_iam_policy.read.arn
}
```

Then call it once per bucket:

```hcl
module "bucket" {
  source   = "./modules/data-bucket"
  for_each = toset(["raw", "silver", "gold"])

  name = "${local.name_prefix}-${each.key}"
  tags = local.common_tags
}
```

## Good habits

- **Configure providers in the root module**, not inside shared modules. A module with its own `provider` block
  can't be used with `for_each` or `count`.
- **Expose few inputs.** A module with a variable for every attribute of the resource adds nothing over the
  resource itself.
- **Output IDs and ARNs**, not whole resource objects, so callers don't depend on internal details.
- **Don't wrap a single resource** unless you're enforcing a rule, as above.
- **Read a public module before using it.** It runs with your credentials.
