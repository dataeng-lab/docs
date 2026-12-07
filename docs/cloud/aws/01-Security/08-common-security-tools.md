# Security Services

- [AWS Shield](#aws-shield)
- [SSM Parameter Store](#ssm-parameter-store)
- [AWS Secrets Manager](#aws-secrets-manager)
- [AWS Audit Manager](#aws-audit-manager)
- [GuardDuty](#guardduty)
- [Macie](#macie)
- [Amazon Inspector](#amazon-inspector)
- [CloudHSM](#cloudhsm)
- [Presigned URLs](#presigned-urls)
- [AWS Certificate Manager (ACM)](#aws-certificate-manager-acm)
- [AWS Artifact](#aws-artifact)
- [Amazon Detective](#amazon-detective)
- [Firewall Manager](#firewall-manager)
- [Network Firewall](#network-firewall)
- [Security Hub](#security-hub)

## AWS Shield

- Free DDoS network protection
- Covers **layer 3** and **layer 4** attacks only
- Protects all AWS customers on ELB, CloudFront and Route 53
- Protects against:
  - [SYN/UDP floods](https://www.cloudflare.com/learning/ddos/syn-flood-ddos-attack/)
  - [Reflection attacks](https://en.wikipedia.org/wiki/Reflection_attack)
  - Other layer 3 and layer 4 attacks

## SSM Parameter Store

- Secure storage for configuration and secrets
- Optional, seamless KMS encryption
- Serverless, scalable, durable, easy SDK
- Versions configuration / secrets
- Access controlled with IAM
- Notifications via Amazon EventBridge
- Integrates with CloudFormation

## AWS Secrets Manager

- Stores app secrets: database credentials, API keys, SSH keys, passwords, etc.
- Supports rotation, and can generate new secrets on rotation
- Integrated with Amazon RDS
- Replicates secrets across AWS Regions, keeping read replicas in sync with the primary

## AWS Audit Manager

- Continuously audits your AWS usage
- Produces auditor reports for PCI, GDPR and more

## GuardDuty

- Threat detection that uses machine learning to continuously watch for malicious behavior
- Looks for:
  - Unusual API calls, calls from a known malicious IP
  - Attempts to disable CloudTrail logging
  - Unauthorized deployments
  - Compromised instances
  - Reconnaissance by would-be attackers
  - Port scanning, failed logins
- Analyzes:
  - CloudTrail logs
  - VPC Flow logs
  - DNS logs

## Macie

- Uses machine learning and pattern matching to find sensitive data in S3

## Amazon Inspector

- Automated security assessment for apps deployed on AWS (security and compliance)
- Inspects the **network**, **EC2 instances**, **Amazon ECR** and **Lambda Functions**
- Two assessment types:
  - Network assessment
  - Host assessment

## CloudHSM

- KMS: AWS manages the encryption software
- CloudHSM: AWS provisions dedicated encryption **hardware** (HSM = Hardware Security Module)
- You manage your own keys entirely, not AWS
- Tamper-resistant hardware
- FIPS 140-2 Level 3 compliance
- Clusters spread across multiple AZs (HA)
- Supports **symmetric** and **asymmetric** encryption (SSL/TLS keys)
- No free tier
- Requires the CloudHSM Client Software

## Presigned URLs

- URL that gives temporary access to upload or download an object
- Common way to share private objects / private S3 buckets
- Generate them with the AWS CLI or SDK

## AWS Certificate Manager (ACM)

- Creates, manages and deploys **public** and **private** SSL certificates for other AWS services
- Certificates are free; you pay for the resources that use them (such as ELB)
- Renewal and deployment can be automated
- Easy to set up

## AWS Artifact

- One place to get compliance info: AWS security and compliance reports, select online agreements
- Free

## Amazon Detective

- Analyzes and investigates security issues or suspicious activity to find the root cause fast

## Firewall Manager

- Single pane of glass for security management
- Centrally sets up and manages firewall rules across accounts and applications in AWS Organizations
- Through AWS Organizations, can enable AWS WAF rules, AWS Shield Advanced protection, security groups, AWS Network Firewall rules and Amazon Route 53 Resolver DNS Firewall rules

## Network Firewall

- Managed service to deploy physical firewall protection across your VPCs

## Security Hub

- One place to see security alerts from services like Amazon GuardDuty, Inspector, Macie and AWS Firewall
- Aggregates alerts
- Runs security best practice checks
- Enables automated remediation
