# Trusted Advisor

Trusted Advisor scans your account and reports where you're not following AWS best practices, with a recommendation for each finding.

## Check categories

- **Cost optimization**: idle load balancers, underused EC2 instances, unattached EBS volumes.
- **Performance**: over-used instances, high-utilization EBS volumes.
- **Security**: open security group ports, root account without MFA, public S3 buckets, exposed access keys.
- **Fault tolerance**: single-AZ RDS, missing EBS snapshots, ASGs in one AZ.
- **Service limits**: usage close to service quotas.
- **Operational excellence**: logging and configuration practices.

## What you get depends on your support plan

| Plan | Checks |
|---|---|
| Basic, Developer | Service limits and a small set of core security checks |
| Business, Enterprise On-Ramp, Enterprise | All checks, the Trusted Advisor API, EventBridge integration, organizational view |

Trusted Advisor also pulls in findings from Security Hub and Compute Optimizer for some checks.
