# AWS Config

Config records the configuration of your resources over time and checks it against rules. It answers "what did this security group look like last Tuesday?" and "which of my buckets aren't encrypted?".

CloudTrail tells you **who did what** (API calls); Config tells you **what the resource looks like** and how that changed.

## How it works

- The **configuration recorder** tracks supported resource types in a Region (all of them, or a list you choose). Recording is per Region, so enable it everywhere you run workloads.
- Every change creates a **configuration item**. Config keeps the history and delivers snapshots and history files to S3 and change notifications to SNS or EventBridge.
- The resource view shows relationships, such as which instances use a security group.

## Rules

- **Managed rules**: hundreds of predefined checks (`s3-bucket-public-read-prohibited`, `encrypted-volumes`, `restricted-ssh`).
- **Custom rules**: written in Lambda or in CloudFormation Guard.
- Evaluated when a resource changes, on a schedule, or both.
- **Proactive mode** (some rules): check a resource definition before it's deployed.
- Rules only report compliance; they don't block anything.

## Remediation

- Attach a Systems Manager Automation runbook to a rule to fix non-compliant resources, manually or automatically (for example, turn on bucket encryption).

## At scale

- **Conformance packs**: a bundle of rules and remediations deployed together (CIS, PCI DSS, operational best practices), across an organization if needed.
- **Aggregators**: collect compliance data from many accounts and Regions into one view.

## Cost

You pay per configuration item recorded and per rule evaluation. Recording every resource type in busy accounts adds up; periodic recording for some resource types reduces it.
