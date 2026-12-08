# Elastic Load Balancing (ELB)

A load balancer gives clients one stable endpoint and spreads their requests across healthy targets in several AZs. It also lets you terminate TLS in one place and add or remove instances without clients noticing. ELB is a managed, regional service: it scales itself, and you pay per hour plus per unit of traffic.

## Load balancer types

| | Application (ALB) | Network (NLB) | Gateway (GWLB) | Classic (CLB) |
|---|---|---|---|---|
| Layer | 7 | 4 | 3 | 4 and 7 |
| Protocols | HTTP, HTTPS, gRPC, WebSocket | TCP, UDP, TLS | All IP traffic (GENEVE) | HTTP, HTTPS, TCP, SSL |
| Routing | Path, host, header, query string, method, source IP | Port | Sends to appliances, then back | None |
| Targets | Instances, IPs, Lambda functions | Instances, IPs, ALB | Instances, IPs (appliances) | Instances |
| Static IP | No (use Global Accelerator or put an NLB in front) | Yes, one per AZ, can be an Elastic IP | No | No |
| Client source IP | Via `X-Forwarded-For` | Preserved | Preserved | Via `X-Forwarded-For` (HTTP) |
| Use it for | Web apps, APIs, microservices, containers | Very high throughput, low latency, non-HTTP protocols, static IPs, PrivateLink | Inline third-party firewalls and inspection | Legacy only, migrate off it |

## Listeners, rules and target groups

- **Listener:** a protocol and port the load balancer accepts connections on (for example, HTTPS:443).
- **Rule** (ALB): conditions plus an action. Actions are forward, redirect (such as HTTP to HTTPS), fixed response, or authenticate (Cognito or any OIDC provider). Rules are evaluated in priority order.
- **Target group:** a set of targets plus their health check settings. One load balancer can route to many target groups; an ALB can also split traffic between groups by weight (handy for blue/green and canary deployments).
- An Auto Scaling group registers its instances in a target group automatically. See [EC2 Auto Scaling](../03-Compute/00-EC2.md).

## Health checks

- The load balancer probes each target (protocol, port, path, interval, healthy/unhealthy thresholds) and only sends traffic to healthy ones.
- The ELB doesn't replace unhealthy instances. If the Auto Scaling group uses ELB health checks, the group does.
- Point the check at a lightweight endpoint (`/health`) that verifies the app can actually serve requests.

## Cross-zone load balancing

With it on, each load balancer node spreads traffic across all registered targets in all AZs, not just the targets in its own AZ. That keeps load even when AZs have different numbers of targets.

| | Default | Inter-AZ data charge |
|---|---|---|
| ALB | On (can be turned off per target group) | No |
| NLB, GWLB | Off | Yes, if turned on |
| CLB | Off | No |

## TLS termination

- Attach certificates from AWS Certificate Manager (ACM) to HTTPS/TLS listeners. ACM renews them for you.
- **SNI** (Server Name Indication) lets one ALB or NLB listener serve several domains, each with its own certificate. CLB doesn't support SNI.
- Security policies control which TLS versions and ciphers are allowed.
- You can re-encrypt to the targets if traffic must be encrypted end to end.

## Sticky sessions

- Bind a client to the same target for a period, using a cookie (ALB, CLB). NLB stickiness works on source IP.
- Useful for apps that keep session state in memory, but it unbalances load. Better: keep sessions in ElastiCache or DynamoDB and leave the targets stateless.

## Client information headers

ALB and CLB (in HTTP mode) replace the client's address with their own, so they add:

- `X-Forwarded-For`: the client's IP
- `X-Forwarded-Proto`: the protocol the client used (http or https)
- `X-Forwarded-Port`: the port the client connected to

NLB preserves the client's source IP by default, so no header is needed.

## Deregistration delay

- Also called connection draining. When a target is deregistered or becomes unhealthy, the load balancer stops sending it new requests but lets in-flight requests finish.
- Default 300 seconds, configurable from 0 to 3600. Lower it for short requests so deployments go faster.

## Common errors

| Code | Meaning |
|---|---|
| 502 Bad Gateway | The target sent an invalid response or closed the connection (app crash, keep-alive timeout shorter than the ALB's idle timeout). |
| 503 Service Unavailable | No healthy targets registered in the target group. |
| 504 Gateway Timeout | The target didn't answer within the idle timeout (default 60 s). |
| 4xx from the ELB itself | Client-side problem, or a rule returned a fixed response. |

## Gotchas

- An ALB or NLB must be enabled in at least two AZs (subnets) in a VPC. It's regional; use Route 53 or Global Accelerator to route across Regions.
- An ALB's IP addresses change over time. Point DNS at its name with a Route 53 alias record, never at an IP.
- Security groups: let the targets accept traffic only from the load balancer's security group.
