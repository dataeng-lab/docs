# Global Accelerator

Global Accelerator gives your application two static anycast IP addresses. Users connect to the nearest AWS edge location, and from there traffic travels over the AWS backbone, not the public internet, to the closest healthy endpoint. You get lower and steadier latency, IPs that never change, and failover between Regions in seconds without waiting for DNS caches to expire.

## How it works

- **Accelerator:** gets 2 static IPv4 addresses (anycast from all edge locations). You can bring your own IPs. Dual-stack accelerators also get IPv6.
- **Listener:** the ports and protocol (TCP or UDP) it accepts.
- **Endpoint group:** one per Region. A **traffic dial** (0–100%) controls how much traffic the Region gets, useful for blue/green deployments or draining a Region.
- **Endpoints:** ALB, NLB, EC2 instances or Elastic IPs. Each has a **weight** within its group.
- Health checks run on the endpoints. Unhealthy ones are taken out within seconds.
- Client source IP can be preserved for ALB and EC2 endpoints.
- Shield Standard DDoS protection is included.

## When to use it

- Clients that need fixed IPs to allowlist (corporate firewalls, IoT devices).
- Non-HTTP traffic: gaming, VoIP, MQTT, anything on TCP or UDP.
- Multi-Region active/active or active/passive setups that need fast, deterministic failover.
- Users far from your Region on unreliable internet paths.

## Global Accelerator vs CloudFront

| | Global Accelerator | CloudFront |
|---|---|---|
| Caching | None, every request reaches your endpoint | Caches content at the edge |
| Protocols | Any TCP or UDP | HTTP and HTTPS (plus WebSocket) |
| Entry point | 2 static anycast IPs | DNS name, IPs change |
| Failover | Seconds, no DNS involved | Origin failover per request |
| Good for | Dynamic, non-HTTP or IP-sensitive apps | Static and cacheable web content, APIs behind a CDN |

Both use the AWS edge network and include Shield Standard.

## Pricing

A fixed hourly fee per accelerator, plus a premium per GB on top of normal data transfer, depending on the source and destination Regions.
