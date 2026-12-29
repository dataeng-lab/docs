# Tools

Ways to work with AWS from a terminal or from code, besides the console.

## AWS CLI v2

Install it with the official installer, not pip (`pip install awscli` gives the old v1):

```bash
# macOS
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o AWSCLIV2.pkg
sudo installer -pkg AWSCLIV2.pkg -target /

# Linux x86_64
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o awscliv2.zip
unzip awscliv2.zip && sudo ./aws/install

aws --version
```

## Configuring credentials

**With IAM Identity Center (recommended).** You get short-lived credentials and no keys on disk:

```bash
aws configure sso          # one-time: SSO start URL, Region, account, role → creates a profile
aws sso login --profile dev
aws s3 ls --profile dev
```

**With access keys** (IAM user, best avoided):

```bash
aws configure              # prompts for key ID, secret, default Region, output format
aws configure --profile prod
```

Settings live in two files:

- `~/.aws/credentials`: access keys, one section per profile.
- `~/.aws/config`: Region, output format, SSO settings and role profiles (`[profile name]`).

A profile can assume a role on top of another one:

```ini
[profile prod-admin]
role_arn = arn:aws:iam::222222222222:role/Admin
source_profile = dev
mfa_serial = arn:aws:iam::111111111111:mfa/alice
```

## Where credentials come from

The CLI and SDKs look for credentials in this order and use the first they find:

1. Command line options (`--profile`)
2. Environment variables: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`, `AWS_PROFILE`
3. Web identity token (`AWS_WEB_IDENTITY_TOKEN_FILE`, e.g. EKS IRSA)
4. Shared config and credentials files (SSO, assume-role and static key profiles)
5. Container credentials (ECS task role, EKS Pod Identity)
6. EC2 instance profile, read from the instance metadata service

On AWS compute, don't configure anything: the role attached to the instance, task or function is picked up automatically. If a call uses the wrong identity, check with `aws sts get-caller-identity`.

## Useful flags

| Flag | Purpose |
|---|---|
| `--profile` | Which profile to use |
| `--region` | Override the default Region |
| `--output` | `json`, `yaml`, `text`, `table` |
| `--query` | JMESPath filter on the output |
| `--dry-run` | Check permissions without making the change (EC2 calls) |
| `--no-cli-pager` | Print without opening a pager, useful in scripts |

```bash
aws ec2 describe-instances \
  --query "Reservations[].Instances[].[InstanceId,State.Name]" \
  --output table
```

## AWS CloudShell

A browser shell in the console, already logged in with your console identity. It has the CLI, Python, git and 1 GB of persistent home storage per Region. Good for quick commands without setting anything up locally.

## SDKs

Official SDKs exist for Python (boto3), Java, JavaScript/TypeScript, Go, .NET, Rust and others. They use the same credential chain as the CLI.

```python
import boto3

s3 = boto3.client("s3")
print([b["Name"] for b in s3.list_buckets()["Buckets"]])
```

## Infrastructure as code

For anything you'll create more than once, use CloudFormation, CDK or Terraform rather than CLI scripts. See [Automation](./08-ManagementGoverance/07-automation.md).
