# Security Services

A short tour of AWS's other security services, grouped by what they're for. DDoS and web filtering (Shield, WAF) are covered in [WAF and Shield](./07-waf.md).

## Secrets and configuration

### AWS Secrets Manager

- Stores secrets such as database passwords, API keys and OAuth tokens, encrypted with KMS.
- **Automatic rotation** on a schedule. Built in for RDS, Aurora, Redshift and DocumentDB; for other secrets, a Lambda function does the rotation.
- Can replicate secrets to other Regions for DR.
- Apps fetch the secret at runtime through the SDK. RDS can also create and manage the master user password in Secrets Manager for you.

### SSM Parameter Store

- Hierarchical key/value store (`/app/prod/db_url`) for configuration and secrets.
- `String`, `StringList`, and `SecureString` (KMS-encrypted).
- Standard tier is free. Parameter history and versions are kept. Changes can trigger EventBridge.
- Can be referenced directly from CloudFormation, ECS task definitions and Lambda.

### Which one?

| | Secrets Manager | Parameter Store |
|---|---|---|
| Cost | Per secret per month + API calls | Standard tier free, advanced tier paid |
| Rotation | Built in | None; write your own |
| Cross-Region replication | Yes | No |
| Max size | 64 KB | 4 KB standard, 8 KB advanced |
| Best for | Credentials that should rotate | App config and simple secrets |

## Keys and certificates

### AWS Certificate Manager (ACM)

- Issues **public** TLS certificates for free and renews them automatically. You validate the domain through DNS (preferred, and automatic with Route 53) or email.
- Certificates deploy to ELB, CloudFront, API Gateway and App Runner. You can't export the private key of a free public certificate to install it on EC2.
- CloudFront only uses certificates from `us-east-1`.
- **AWS Private CA** (paid) issues private certificates for internal services.

### CloudHSM

- Dedicated hardware security modules in your VPC. You alone manage the keys and users; AWS can't access the key material.
- Validated to FIPS 140-2 Level 3 (the newer `hsm2m.medium` type is FIPS 140-3 Level 3).
- Run at least two HSMs in different AZs as a cluster for HA. No free tier, and you pay per HSM-hour.
- Use it when compliance requires single-tenant HSMs, or when you need standard APIs (PKCS#11, JCE, CNG). Otherwise [KMS](./04-kms.md) is simpler. KMS can use CloudHSM as a custom key store.

## Threat detection and investigation

### GuardDuty

- Managed threat detection. Turn it on and it starts analyzing CloudTrail management events, VPC Flow Logs and DNS logs. There are no agents to deploy for the base service.
- Optional protection plans: S3 data events, EKS audit logs, runtime monitoring (EC2, ECS, EKS), RDS/Aurora login activity, Lambda network activity, malware scanning of EBS volumes and S3 uploads.
- Finds things like crypto-mining instances, calls from known malicious IPs, credential exfiltration, attempts to disable CloudTrail, and port scans.
- Send findings to EventBridge to automate a response, such as isolating an instance. Run it across the organization from a delegated admin account.

### Amazon Detective

- Takes findings from GuardDuty, Security Hub and others, and builds a graph from CloudTrail, VPC Flow Logs and EKS logs, to investigate the root cause: which role did what, from where, and what else it touched.

### Amazon Macie

- Discovers sensitive data (PII, credentials, financial data) in S3 using managed and custom data identifiers.
- Also flags risky bucket settings: public, unencrypted, or shared outside the account.

### Amazon Inspector

- Continuous vulnerability scanning for **EC2 instances** (via SSM agent or agentless snapshots), **ECR container images**, and **Lambda functions** (packages, and optionally code).
- Rescans automatically when a new CVE is published. Risk scores take into account network reachability.

## Posture and compliance

### AWS Security Hub

- One place for security findings from GuardDuty, Inspector, Macie, IAM Access Analyzer, Firewall Manager and partner tools, normalized to one format.
- Runs automated checks against standards: AWS Foundational Security Best Practices, CIS, PCI DSS, NIST. Relies on AWS Config.
- Aggregates across accounts and Regions. Findings can trigger EventBridge rules for automated remediation.

### AWS Audit Manager

- Continuously collects evidence from your AWS usage and maps it to frameworks (PCI DSS, GDPR, HIPAA, SOC 2...), to prepare audits.

### AWS Artifact

- Free self-service portal to download AWS's compliance reports (SOC, ISO, PCI) and accept agreements such as a HIPAA BAA.

## Network protection

### AWS Firewall Manager

- Central management of firewall rules across the accounts of an AWS Organization: WAF web ACLs, Shield Advanced, security groups, Network Firewall, and Route 53 Resolver DNS Firewall.
- New accounts and resources automatically get the policies applied.

### AWS Network Firewall

- A managed, stateful network firewall and intrusion prevention system for VPCs. You deploy endpoints in dedicated subnets and route traffic through them.
- Supports stateless and stateful rules, domain allow/deny lists (e.g. restrict outbound traffic to known hosts), and Suricata-compatible IPS rules.
- Use it to inspect traffic between VPCs, on-premises networks and the internet, which security groups and NACLs can't do.
