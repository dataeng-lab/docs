# Load balancing

Azure has four load-balancing services. Two questions pick the right one: is the traffic **global** (users in several regions, failover between regions) or **regional**, and is it **HTTP(S)** or any TCP/UDP?

| | HTTP(S) | Any TCP/UDP |
|---|---|---|
| **Global** | Azure Front Door | Traffic Manager (DNS), or a cross-region Load Balancer |
| **Regional** | Application Gateway | Azure Load Balancer |

They combine: for example Front Door in front of an Application Gateway in each region, with a Load Balancer for the internal database tier.

## Azure Load Balancer

A layer 4 load balancer for TCP and UDP. It forwards packets without looking at HTTP, so it's fast and works for any protocol.

- **Public** (internet-facing IP) or **internal** (private IP inside a VNet).
- Backend pool: VMs, scale sets or IP addresses.
- **Health probes** (TCP, HTTP, HTTPS) take unhealthy instances out of rotation.
- **Load-balancing rules** map a frontend IP and port to the backend pool. **HA ports** balance all ports at once (internal LB only), used in front of network appliances.
- **Inbound NAT rules** forward a port to one specific VM.
- **Outbound rules** give backend VMs outbound internet access through the LB's public IP.
- Zone-redundant frontends survive a zone failure.
- **Gateway Load Balancer** chains third-party appliances (firewalls, packet inspection) transparently in front of another LB or VM.
- **Cross-region Load Balancer** gives one global static IP in front of regional Standard Load Balancers.

:::note
The Basic Load Balancer was retired on September 30, 2025. Use the Standard SKU, which has an SLA, zone redundancy and is closed to inbound traffic until an NSG allows it.
:::

## Application Gateway

A regional layer 7 load balancer for HTTP and HTTPS.

- **Routing** by URL path (`/images/*` to one pool, `/api/*` to another) and by host name (several sites on one gateway).
- **TLS termination** at the gateway, or **end-to-end TLS** that re-encrypts to the backend. Certificates can come from Key Vault.
- **Session affinity** (cookie-based), redirects (HTTP to HTTPS), header and URL rewrites.
- **Autoscaling** and zone redundancy (v2).
- **WAF** tier adds a web application firewall. See [Network security](./03-network-security.md).
- Backends: VMs, scale sets, App Service, IPs or FQDNs, including on-premises.
- For AKS: **Application Gateway for Containers** (the newer option, managed through Kubernetes Gateway API or Ingress) or the older Application Gateway Ingress Controller (AGIC).
- Runs in its own dedicated subnet.

:::note
Application Gateway v1 (Standard and WAF) was retired on April 28, 2026. Use v2 (Standard_v2 or WAF_v2).
:::

## Azure Front Door

A global layer 7 entry point that combines load balancing, a CDN and a WAF, running at Microsoft's edge locations.

- Users connect to the nearest edge location; Front Door forwards to the best healthy **origin** (App Service, Application Gateway, storage static website, any public endpoint) over the Microsoft network.
- **Caching** of static content at the edge, compression, and rules to rewrite or redirect.
- Health probes and **failover between regions**, with priority and weight per origin.
- Managed TLS certificates for custom domains.
- **Standard** tier: CDN, routing, basic WAF custom rules. **Premium** tier adds managed WAF rule sets, bot protection and **Private Link origins** (reach origins that have no public endpoint).
- Lock origins so they only accept traffic from your Front Door profile (check the `X-Azure-FDID` header and the `AzureFrontDoor.Backend` service tag).

:::note
Front Door is also Azure's CDN now. Azure CDN from Edgio was retired on January 15, 2025, and Azure CDN Standard from Microsoft (classic) and Front Door (classic) are being retired in favor of Front Door Standard/Premium. New deployments should use Front Door Standard or Premium.
:::

## Traffic Manager

A **DNS-based** global traffic router. It answers DNS queries with the address of the endpoint to use; traffic then goes directly from the client to that endpoint.

- Works for any protocol, because it never sees the traffic itself.
- Routing methods:
  - **Priority:** primary with failover.
  - **Weighted:** split traffic by weight.
  - **Performance:** lowest-latency endpoint for the user.
  - **Geographic:** endpoint by user location (data residency).
  - **Multivalue:** return several healthy endpoints.
  - **Subnet:** endpoint by the user's IP range.
- Failover speed depends on DNS TTLs and client caching, so it's slower than Front Door.

## Gotchas

- Don't confuse the Load Balancer health probe with an application health check: a probe on port 80 says the port is open, not that the app works. Use an HTTP probe on a health endpoint.
- Application Gateway and Front Door both terminate TLS, so the client IP reaches your app in `X-Forwarded-For`, not as the source address.
- Put a WAF in one place (Front Door or Application Gateway) unless you have a reason for both.
