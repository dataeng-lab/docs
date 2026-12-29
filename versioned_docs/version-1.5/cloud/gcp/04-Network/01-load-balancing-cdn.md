# Load balancing and CDN

Cloud Load Balancing is a family of managed, software-defined load balancers. There are no instances to size: you pick a type based on the traffic (HTTP or not), who calls it (internet or internal) and whether it must be global. Cloud CDN caches content at Google's edge for the HTTP load balancers.

## Load balancer types

| Type | Layer | Scope | Typical use |
|---|---|---|---|
| **Global external Application Load Balancer** | 7 (HTTP/HTTPS/HTTP2/gRPC) | Global, one anycast IP | Public websites and APIs, multi-region backends, Cloud CDN and Cloud Armor |
| **Regional external Application Load Balancer** | 7 | One region | Public HTTP apps that must keep traffic in one region |
| **Internal Application Load Balancer** | 7 | Regional or cross-region | HTTP services called from inside the VPC |
| **Proxy Network Load Balancer** (external or internal) | 4 (TCP, optional SSL offload) | Global or regional | Non-HTTP TCP traffic that needs proxying or TLS termination |
| **Passthrough Network Load Balancer** (external or internal) | 4 (TCP, UDP, other IP protocols) | Regional | UDP, preserving the client IP, very high throughput, internal next hop for appliances |

- **Proxy** load balancers terminate the connection and open a new one to the backend. **Passthrough** ones forward packets, so backends see the client's IP and respond directly.
- **Network service tiers:** Premium tier (default) carries traffic on Google's network as close to the user as possible and is required for global load balancers. Standard tier enters Google's network near the region and is cheaper.

## How an Application Load Balancer is built

- **Forwarding rule:** the IP address and port.
- **Target proxy:** holds the TLS certificates (Google-managed or your own) and SSL policy.
- **URL map:** routes by host and path to backend services, and can redirect, rewrite or split traffic.
- **Backend service:** a group of backends plus health check, session affinity, timeouts, Cloud CDN and Cloud Armor settings.
- **Backends:**
  - Managed instance groups.
  - **Network endpoint groups (NEGs):** zonal NEGs for GKE pods (container-native load balancing), **serverless NEGs** for Cloud Run and App Engine, internet NEGs for external origins, PSC NEGs.
  - Cloud Storage buckets (backend buckets) for static content.

## Health checks

- The load balancer only sends traffic to backends passing their health check (HTTP, HTTPS, HTTP/2, TCP, SSL, gRPC).
- Firewall rules must allow the health check source ranges (`35.191.0.0/16` and `130.211.0.0/22`). Forgetting this is the classic reason every backend shows unhealthy.
- MIG autohealing uses its own health check, usually with more lenient thresholds.

## Security

- **Cloud Armor** attaches to backend services: WAF rules (preconfigured OWASP rules), IP and geo allow/deny lists, rate limiting and DDoS protection. See [Security services](../01-Security/02-security-services.md).
- **IAP** can sit on an Application Load Balancer to require Google sign-in in front of internal apps.

## Cloud CDN

- Enabled per backend service or backend bucket on an external Application Load Balancer. Content is cached at Google's edge locations.
- **Cache modes:** cache static content (default, based on content type), use origin headers (`Cache-Control`), or force cache all.
- **Cache keys** decide which parts of the URL (host, query string, headers, cookies) make a separate cache entry.
- **Signed URLs and signed cookies** give time-limited access to private content.
- **Invalidation** removes cached objects by path, but it's slow and rate-limited. Prefer versioned file names for releases.
- **Media CDN** is a separate product for large video streaming and downloads.

## Choosing

- Public HTTP(S) app: global external Application Load Balancer.
- Internal microservices over HTTP: internal Application Load Balancer, or a service mesh.
- UDP or need the client IP: passthrough Network Load Balancer.
- TCP with TLS termination: proxy Network Load Balancer.
