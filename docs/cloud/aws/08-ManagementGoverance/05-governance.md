# Governance

Smaller services for sharing resources between accounts, managing configuration, directory services and cost.

## Resource Access Manager (RAM)

RAM shares resources from one account with other accounts, so you don't duplicate them.

- Common shares: VPC subnets (a central network team owns the VPC, workload accounts launch into shared subnets), Transit Gateways, Route 53 Resolver rules, License Manager configurations, Aurora clusters, Glue Data Catalog resources, prefix lists.
- Within your organization, shares are accepted automatically once you enable sharing with Organizations. Outside it, the other account must accept an invitation.
- The owner keeps control; consumers use the resource under their own IAM permissions.

## Cross-account role access

The usual way for a user or service in account A to work in account B:

1. In account B, create an IAM role whose **trust policy** allows account A (or a specific role in it) to assume it.
2. In account A, allow the principal to call `sts:AssumeRole` on that role.
3. The principal calls `AssumeRole` and gets temporary credentials for the role.

- Session duration: 15 minutes to the role's maximum (1 to 12 hours), default 1 hour.
- When one assumed role assumes another (**role chaining**), the session is capped at 1 hour.
- For third parties, require an **external ID** in the trust policy to avoid the confused deputy problem.

## AWS AppConfig

AppConfig deploys feature flags and runtime configuration without redeploying code. It's part of Systems Manager.

- Store configuration as feature flags or free-form documents (in AppConfig, S3, Parameter Store or Secrets Manager).
- **Validators** (JSON Schema or a Lambda function) reject bad config before it goes out.
- **Deployment strategies** roll changes out gradually (for example, 10 % of targets every few minutes).
- If a CloudWatch alarm goes off during the rollout, AppConfig **rolls back automatically**.
- Apps fetch config through the AppConfig Agent (Lambda extension, ECS/EKS sidecar) or the API, and cache it locally.

## Directory Service

Managed Microsoft Active Directory options:

| Option | What it is | Use when |
|---|---|---|
| AWS Managed Microsoft AD | A real AD running in AWS, managed by AWS | You need AD in AWS, optionally with a trust to your on-prem AD |
| AD Connector | A proxy that sends authentication requests to your on-prem AD | Users stay on-prem; you just want AWS apps to use them |
| Simple AD | A Samba-based, AD-compatible directory | Small, basic needs with no trust relationships |

Used by WorkSpaces, RDS for SQL Server, FSx for Windows File Server, EC2 domain join and IAM Identity Center.

## Compute Optimizer

- Recommends right-sized resources from their CloudWatch utilization history, using machine learning.
- Covers EC2 instances, Auto Scaling groups, EBS volumes, Lambda functions, ECS services on Fargate, RDS and Aurora databases, and commercial software licenses.
- Flags each resource as under-provisioned, over-provisioned or optimized, with estimated savings.
- Free for the default 14-day lookback; enhanced recommendations (up to 93 days) cost extra.

## Cost management

- **Cost Explorer**: explore spend by service, account, tag or Region; forecasts; RI and Savings Plans recommendations.
- **AWS Budgets**: alerts when actual or forecast spend or usage crosses a threshold. Budget actions can apply an SCP or IAM policy automatically.
- **Cost and Usage Report (CUR 2.0, via Data Exports)**: the most detailed billing data, delivered to S3 and queryable with Athena.
- **Cost allocation tags**: activate tags (`team`, `project`) in the billing console so costs can be grouped by them.
- **Cost Anomaly Detection**: ML-based alerts for unusual spend.
