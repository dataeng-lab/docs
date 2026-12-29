# Route 53

Route 53 is AWS's DNS service. It registers domain names, answers DNS queries for your zones (it's authoritative, with a 100% availability SLA), checks the health of your endpoints, and can route users to different endpoints depending on health, location or latency. It's a global service.

## Hosted zones

- A **hosted zone** holds the records for a domain and its subdomains.
- **Public hosted zone:** answers queries from the internet.
- **Private hosted zone:** answers only from inside the VPCs you associate with it. Use it for internal names like `db.internal.example.com`. The VPC needs DNS resolution and DNS hostnames turned on.
- Each hosted zone costs a small monthly fee; queries are billed per million (alias queries to AWS resources are free).

## Record types

| Record | Purpose | Example |
|---|---|---|
| **A** | Name to IPv4 address | `example.com → 192.0.2.1` |
| **AAAA** | Name to IPv6 address | `example.com → 2001:db8::1` |
| **CNAME** | Name to another name. Not allowed at the zone apex | `blog.example.com → example.net` |
| **Alias** | Route 53 extension: name to an AWS resource. Works at the apex | `example.com → d123.cloudfront.net` |
| **NS** | Name servers for the zone | `example.com → ns-123.awsdns-45.org` |
| **MX** | Mail servers, with priority | `example.com → 10 mail.example.com` |
| **TXT** | Free text: domain verification, SPF, DKIM | `"v=spf1 include:amazonses.com ~all"` |
| **SRV** | Host and port for a service | `_sip._tcp.example.com → 10 60 5060 sip.example.com` |
| **PTR** | IP to name (reverse DNS) | `1.2.0.192.in-addr.arpa → example.com` |
| **CAA** | Which certificate authorities may issue certificates for the domain | `0 issue "amazon.com"` |
| **SOA** | Zone admin info (primary name server, contact, timers) | Created automatically |

### Alias vs CNAME

- An alias record points to an AWS resource: ALB/NLB, CloudFront, API Gateway, S3 website endpoint, Elastic Beanstalk, VPC interface endpoint, Global Accelerator, or another record in the same zone.
- It works at the zone apex (`example.com`), which a CNAME can't.
- Route 53 follows the target's IP changes for you, and queries to AWS resources are free.
- You can't set a TTL on an alias, and it **can't point to an EC2 instance's DNS name**. Use an A record with an Elastic IP for that.

## TTL

- How long resolvers and clients cache the answer.
- High TTL: fewer queries (cheaper) but changes take longer to propagate.
- Lower the TTL a day before a planned migration, then raise it again afterwards.

## Routing policies

| Policy | What it does |
|---|---|
| **Simple** | Returns one record, or all values in random order if there are several. No health checks. |
| **Weighted** | Splits traffic by weight (for example 90/10 for a canary). Weight 0 stops traffic to a record. |
| **Latency** | Sends users to the Region with the lowest latency for them. |
| **Failover** | Active/passive: returns the primary while its health check passes, otherwise the secondary. |
| **Geolocation** | Routes by the user's continent, country or US state. Add a default record for unmatched locations. |
| **Geoproximity** | Routes by distance between users and resources, adjustable with a **bias** that grows or shrinks a resource's area. Configured through Traffic Flow. |
| **IP-based** | Routes by the client's IP range (CIDR blocks you define), for example to send an ISP's users to a specific endpoint. |
| **Multivalue answer** | Returns up to 8 healthy records at random. Client-side load balancing, not a replacement for an ELB. |

**Traffic Flow** is a visual editor for combining these policies into versioned policy trees.

## Health checks

- **Endpoint check:** Route 53 checkers around the world call your HTTP, HTTPS or TCP endpoint. Healthy if enough of them succeed. Can look for a string in the first 5,120 bytes of the response.
- **Calculated check:** combines other health checks with AND, OR or "at least N".
- **CloudWatch alarm check:** follows the state of an alarm. This is how you monitor **private** resources, since the checkers can't reach inside your VPC.
- Health checks drive failover, and can be used with weighted, latency, geolocation, geoproximity, IP-based and multivalue records.
- Your firewall must allow the Route 53 health checker IP ranges.

## Resolver

- Every VPC has a built-in DNS resolver at the VPC CIDR base + 2 (for example `10.0.0.2`).
- For hybrid DNS:
  - **Inbound endpoint:** on-premises DNS servers forward queries for AWS names to the VPC.
  - **Outbound endpoint** plus **forwarding rules:** the VPC forwards queries for on-premises domains (for example `corp.local`) to your DNS servers.
- **Resolver DNS Firewall:** blocks or allows queries to listed domains, for example to stop data exfiltration over DNS.

## Other features

- **Domain registration:** Route 53 is also a registrar. A registered domain gets a public hosted zone automatically, but you can use another DNS provider (update the NS records at the registrar).
- **DNSSEC signing** for public hosted zones, and DNSSEC validation in the Resolver.
- **Query logging** for public zones (to CloudWatch Logs) and Resolver query logs for VPC traffic.
