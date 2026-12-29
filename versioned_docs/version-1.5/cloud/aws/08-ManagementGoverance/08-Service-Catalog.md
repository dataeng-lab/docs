# AWS Service Catalog

Service Catalog lets a platform team publish approved CloudFormation (or Terraform) templates as **products**, so other teams can launch them without needing broad IAM permissions.

- **Product**: a template with versions, for example "an encrypted S3 bucket with logging".
- **Portfolio**: a set of products, shared with IAM users, groups or roles, or with other accounts and OUs.
- **Constraints**:
  - Launch constraint: the product is deployed with an IAM role you specify, so users don't need permissions on the underlying resources.
  - Template constraint: limit parameter values (only `t3` instances, only certain Regions).
- **Updates**: publish a new product version; users update their provisioned products when ready.
- Control Tower's Account Factory is a Service Catalog product.
