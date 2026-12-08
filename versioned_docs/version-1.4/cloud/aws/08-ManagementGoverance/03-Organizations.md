# AWS Organizations

Organizations groups many AWS accounts under one **management account**. You get one bill, central policies, and an account structure you can organize by team or environment. Running separate accounts for prod, dev, security and logging is the standard way to limit the blast radius of mistakes, and Organizations is what makes that manageable.

## Structure

- **Management account**: creates the organization, pays the bill, and manages policies. Keep workloads out of it.
- **Member accounts**: created from the organization or invited into it. An account belongs to one organization at a time.
- **Organizational units (OUs)**: folders for accounts, which can be nested (for example `Security`, `Workloads/Prod`, `Workloads/Dev`, `Sandbox`). Policies attached to an OU apply to everything below it.
- **Delegated administrator**: let a member account (say, the security account) manage a service such as GuardDuty or Security Hub for the whole organization, so day-to-day work doesn't happen in the management account.

Two feature sets: **consolidated billing only**, or **all features** (needed for policies). New organizations use all features.

## Consolidated billing

- One payment method and one bill for all accounts.
- Usage is combined for volume pricing tiers (S3, data transfer).
- Reserved Instances and Savings Plans discounts are shared across accounts by default.

## Policies

### Service control policies (SCPs)

SCPs set the **maximum** permissions for IAM users and roles in member accounts. They don't grant anything; an action must be allowed by both the SCP and the IAM policy.

- Don't apply to the management account.
- Apply to the root user of member accounts.
- Two strategies:
  - **Deny list**: keep the default `FullAWSAccess` and add explicit denies. Easier to run.
  - **Allow list**: remove `FullAWSAccess` and allow only specific services. Tighter, more maintenance.

Example: block leaving the organization and restrict usage to two Regions.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyLeaveOrg",
      "Effect": "Deny",
      "Action": "organizations:LeaveOrganization",
      "Resource": "*"
    },
    {
      "Sid": "DenyOtherRegions",
      "Effect": "Deny",
      "NotAction": ["iam:*", "organizations:*", "sts:*", "support:*", "cloudfront:*", "route53:*"],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": { "aws:RequestedRegion": ["eu-west-1", "eu-west-3"] }
      }
    }
  ]
}
```

Global services (IAM, CloudFront, Route 53) are excluded from the Region rule because their API calls go to `us-east-1`.

### Other policy types

- **Resource control policies (RCPs)**: maximum permissions on resources (S3 buckets, KMS keys, SQS queues, Secrets Manager secrets, STS), whoever calls them. Useful for a data perimeter, for example "nobody outside the org can read our buckets".
- **Tag policies**: enforce consistent tag keys and values.
- **Backup policies**: deploy AWS Backup plans across accounts.
- **AI services opt-out policies**: stop AWS AI services from storing your content to improve their models.

## Related

- [Control Tower](./04-ControlTower.md) sets up an organization with a recommended structure and guardrails.
- [Cross-account roles and RAM](./05-governance.md) for sharing access and resources between accounts.
