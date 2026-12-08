# AWS Control Tower

Control Tower sets up and runs a multi-account environment that follows AWS best practices. It builds on [Organizations](./03-Organizations.md), IAM Identity Center, CloudTrail, Config and Service Catalog, so you don't wire them together yourself.

## Landing zone

Setting up Control Tower creates a **landing zone**:

- An organization with a `Security` OU (plus OUs you add).
- A **log archive account** that collects CloudTrail and Config logs from every account.
- An **audit account** that security teams use to review all accounts.
- IAM Identity Center for single sign-on into the accounts.

## Account Factory

- Creates new accounts that already have the baseline: logging, guardrails, network settings, SSO access.
- Available through the console or Service Catalog.
- **Account Factory for Terraform (AFT)** does the same from a Terraform pipeline, with your own customizations.

## Controls (guardrails)

| Type | How it works | Example |
|---|---|---|
| Preventive | SCPs or RCPs block the action | Disallow deleting the log archive |
| Detective | Config rules flag non-compliant resources | Detect S3 buckets with public read |
| Proactive | CloudFormation hooks check resources before they're created | Block a stack that creates an unencrypted volume |

Controls are labeled mandatory, strongly recommended or elective, and you enable them per OU.

## Drift

Control Tower detects **drift** when someone changes its resources outside Control Tower (for example, moving an account between OUs in Organizations or editing a managed SCP). You fix it by re-registering the OU or repairing the landing zone.

## Control Tower or plain Organizations?

- Starting a new multi-account setup and happy with AWS's opinions: Control Tower.
- You need full control of every piece, or already have a mature custom setup: Organizations with your own tooling.
