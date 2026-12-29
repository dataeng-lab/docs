# Identity and Access Management (IAM)

IAM controls who can call which AWS API on which resource. Every request to AWS is authenticated (who are you?) and then authorized against policies (are you allowed?). IAM is global and free.

## Identities

- **Root user**: the account owner. It can do everything, and policies can't restrict it, except for SCPs in an organization. Turn on MFA, delete any root access keys, and lock the user away.
- **IAM user**: a long-lived identity with a password (console) and/or access keys (CLI/SDK). Avoid them for people; use IAM Identity Center instead. They are still sometimes used for systems that can't assume roles.
- **IAM group**: a set of users that share policies. Groups can't be nested, and a group is not a principal (you can't name it in a resource policy).
- **IAM role**: an identity with permissions but no long-term credentials. A trusted principal *assumes* it and gets temporary credentials from [STS](./01-sts.md). Use roles for EC2 instances, Lambda functions, cross-account access and federated users.
- **Principal**: whatever makes the request: a user, an assumed-role session, a federated user, or an AWS service.

**Users vs roles:** prefer roles. Their credentials expire on their own, so there are no keys to leak or rotate.

## Policies

A policy is a JSON document of statements. Each statement has an `Effect` (Allow/Deny), `Action`, `Resource`, and optionally a `Condition`.

**Identity-based policy**: attached to a user, group or role. It says what that identity can do.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["s3:GetObject"],
    "Resource": "arn:aws:s3:::my-bucket/*",
    "Condition": {"Bool": {"aws:SecureTransport": "true"}}
  }]
}
```

**Resource-based policy**: attached to a resource (S3 bucket, SQS queue, KMS key, Lambda function). It names a `Principal`, which is how you grant access to another account without a role.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "AllowAccountBRead",
    "Effect": "Allow",
    "Principal": {"AWS": "arn:aws:iam::222222222222:root"},
    "Action": "s3:GetObject",
    "Resource": "arn:aws:s3:::my-bucket/*"
  }]
}
```

### Managed vs inline

| Type | Who writes it | Notes |
|---|---|---|
| AWS managed | AWS | Ready to use (e.g. `ReadOnlyAccess`). You can't edit it, and AWS may update it. Often broader than you need. |
| Customer managed | You | Reusable, versioned, and can be attached to many identities. The default choice. |
| Inline | You | Embedded in a single user, group or role and deleted with it. Use it only for a strict one-to-one link. |

### Other policy types that limit permissions

These never grant anything. They only cap what identity policies can grant.

- **Permissions boundary**: the maximum permissions a user or role can have. Used to let developers create roles without being able to escalate privileges.
- **Service Control Policy (SCP)**: set in AWS Organizations. It caps every principal in an account or OU, including the root user.
- **Session policy**: passed when assuming a role, to narrow that session.

### How AWS evaluates a request

1. By default everything is denied (implicit deny).
2. If any applicable policy has an explicit **Deny**, the request is denied. A Deny always wins.
3. Otherwise, it is allowed only if an **Allow** exists and no SCP, permissions boundary or session policy blocks it.

For cross-account access, both sides must allow it: the caller's identity policy and the resource policy (or the target role's trust policy).

### Conditions

Conditions make policies precise. Common keys:

- `aws:SourceIp`, `aws:SourceVpce`: restrict by network
- `aws:MultiFactorAuthPresent`: require MFA
- `aws:PrincipalOrgID`: allow any account in your organization
- `aws:RequestedRegion`: block Regions you don't use
- `aws:ResourceTag/...`, `aws:PrincipalTag/...`: tag-based access control (ABAC)

## Credentials

- **Console password**: for IAM users signing in to the console.
- **Access keys**: an access key ID plus a secret access key, for the CLI and SDKs. A user can have at most two, so you can rotate without downtime. Long-lived, so avoid them where a role works.
- **Temporary credentials**: issued by STS when assuming a role. They include a session token and expire.
- **MFA**: virtual app, hardware TOTP token, or FIDO2 security key/passkey. An admin can assign MFA, or users can manage their own if a policy allows it. A policy can require MFA through the `aws:MultiFactorAuthPresent` condition.

## IAM Identity Center

The recommended way to give people access to AWS. It connects your identity provider (Entra ID, Okta, Google, or its own directory) and maps users and groups to **permission sets** in each account of the organization. Users sign in once and get short-lived role credentials. No IAM users needed. See [Identity Federation](./02-identityFederation.md).

## Auditing tools

- **IAM Access Analyzer**: finds resources shared outside your account or organization, finds unused roles, keys and permissions, validates policies, and can generate a least-privilege policy from CloudTrail activity.
- **Credential report**: a CSV of every user with password and key age, last use and MFA status.
- **Last accessed information**: shows which services a role or user actually used, so you can remove the rest.
- **CloudTrail**: records every IAM and STS call (see [CloudTrail](./06-cloudTrail.md)).

## Best practices

- Lock down the root user: MFA, no access keys, a group email address as the owner.
- Use Identity Center for people and roles for workloads. Avoid long-lived access keys.
- Grant least privilege. Start from a narrow policy and widen it based on what Access Analyzer reports, rather than starting from `*`.
- Require MFA for humans.
- Use permissions boundaries when you delegate role creation, and SCPs for organization-wide guardrails.
- Review regularly: unused roles, old keys, public or cross-account access.
