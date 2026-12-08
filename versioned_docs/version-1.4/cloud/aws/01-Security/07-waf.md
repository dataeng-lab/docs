# WAF and Shield

AWS WAF filters HTTP(S) requests at layer 7 before they reach your app: SQL injection, cross-site scripting, bad bots, abusive IPs. AWS Shield protects against DDoS attacks. They are often used together in front of CloudFront or an ALB.

## AWS WAF

**What it can protect:** CloudFront distributions, Application Load Balancers, API Gateway REST APIs, AppSync GraphQL APIs, Cognito user pools, App Runner services, and Verified Access instances. It can't sit in front of an NLB or an EC2 instance directly.

**How it's organized:**

- **Web ACL**: attached to the resource. It holds an ordered list of rules and a default action (allow or block).
- **Rule**: a match condition plus an action: allow, block, count (monitor only), CAPTCHA, or challenge. You can match on IP sets, country, headers, query string, body, URI, size, or regex.
- **Rule group**: a reusable set of rules.
- **Managed rule groups**: maintained by AWS or by Marketplace sellers. Examples: core rule set (OWASP-style), known bad inputs, SQL database, IP reputation, anonymous IP lists. Start with these.
- **Rate-based rules**: block an IP (or other key) that goes over a request count in a time window. A cheap fix for brute force and scraping.
- **Bot Control** and **Fraud Control** (account takeover, fake account creation): paid managed rule groups.

**Tips:**

- Deploy new rules in **count** mode first and read the logs before switching to block.
- Send logs to CloudWatch Logs, S3 or Firehose.
- Use Firewall Manager to apply the same web ACLs across accounts.

## AWS Shield

| | Shield Standard | Shield Advanced |
|---|---|---|
| Cost | Free, automatic for everyone | Monthly subscription per organization, plus data transfer fees |
| Protects | Layer 3/4 attacks (SYN/UDP floods, reflection) on all AWS edge services | Adds tuned detection for EC2 Elastic IPs, ELB, CloudFront, Global Accelerator and Route 53, and automatic layer 7 mitigation through WAF |
| Extras | None | Shield Response Team (SRT) access, cost protection for scaling during an attack, attack visibility and metrics |

## Which control does what

| Control | Layer | Scope | Use for |
|---|---|---|---|
| Security group | 3-4 | ENI / instance | Allow ports and sources (stateful, allow only) |
| Network ACL | 3-4 | Subnet | Coarse deny rules (stateless) |
| AWS Network Firewall | 3-7 | VPC | Inspect and filter all VPC traffic, domain filtering, IDS/IPS |
| AWS WAF | 7 (HTTP) | CloudFront, ALB, API Gateway... | Web exploits, bots, rate limiting |
| AWS Shield | 3-4 (+7 with Advanced) | Edge and public endpoints | DDoS |
