# Network security

NSGs filter traffic per subnet, but most production setups add more layers: Azure Firewall for central control of traffic between networks and to the internet, a web application firewall for HTTP attacks, and DDoS Protection for volumetric attacks.

| | NSG | Azure Firewall | WAF | DDoS Protection |
|---|---|---|---|---|
| Layer | 3-4 | 3-7 | 7 (HTTP) | 3-4 |
| Filters on | IP, port, protocol, service tags | IP, port, FQDN, URL and threat intelligence | HTTP requests (SQL injection, XSS, bots) | Traffic volume patterns |
| Scope | Subnet or NIC | Central, usually in the hub VNet | Front Door or Application Gateway | Public IPs in a VNet |
| Cost | Free | Hourly plus per GB | Per policy and per request (Front Door) or gateway tier | Infrastructure protection free; paid tiers per VNet or per IP |

## Azure Firewall

A managed, stateful firewall with built-in high availability and autoscaling.

- **Rule types:**
  - **DNAT rules** translate inbound traffic on a firewall public IP to a private IP.
  - **Network rules** filter by IP, port and protocol.
  - **Application rules** filter outbound HTTP/HTTPS by **FQDN** (e.g. allow `*.ubuntu.com`), including FQDN tags for Microsoft services.
- **SKUs:**
  - **Basic:** small environments, limited throughput.
  - **Standard:** threat intelligence filtering, DNS proxy, FQDN filtering on network rules.
  - **Premium:** adds **TLS inspection**, **IDPS** (intrusion detection and prevention), URL filtering and web categories.
- Rules live in a **Firewall Policy**, which can be inherited (a base policy from the security team, child policies per app). **Firewall Manager** manages policies across many firewalls and Virtual WAN hubs.
- Usually deployed in the hub VNet, with UDRs sending spoke traffic to it. See [Virtual networks](./00-vnet.md).
- **Forced tunneling** sends internet-bound traffic on to an on-premises firewall instead of straight out.
- Logs go to Log Analytics; use the structured logs and the built-in workbook.

## DDoS Protection

- **DDoS infrastructure protection** is always on and free for every Azure service. It defends the Azure platform but isn't tuned to your app.
- **DDoS Network Protection** (paid, per VNet plan covering up to 100 public IPs): adaptive tuning to your traffic, attack telemetry and alerts, access to Microsoft's DDoS rapid response team, and **cost protection** (credits for scale-out costs caused by an attack).
- **DDoS IP Protection** (paid, per public IP): the same mitigation for individual IPs, without rapid response or cost protection. Cheaper when you only have a few public IPs.
- These replace the old "Basic" and "Standard" tier names.
- DDoS Protection covers layers 3 and 4. Use a WAF for HTTP floods and application attacks.

## Web Application Firewall (WAF)

- Runs on **Front Door** (global, at the edge) or **Application Gateway** (regional). See [Load balancing](./01-load-balancing.md).
- **Managed rule sets:** Microsoft's Default Rule Set (DRS), based on the OWASP Core Rule Set, against SQL injection, cross-site scripting, protocol abuse and more.
- **Custom rules:** block or allow by IP, country, header or query string, plus **rate limiting**.
- **Bot protection:** block known bad bots, allow good ones (search engines).
- **Detection mode** logs matches only; **prevention mode** blocks them. Start in detection, review false positives, add exclusions, then switch to prevention.
- One WAF policy can be shared by several sites.

## Defense in depth, a typical layout

1. Front Door with WAF (or Application Gateway with WAF) for inbound web traffic.
2. DDoS Network Protection on the VNets that hold public IPs.
3. A hub VNet with Azure Firewall inspecting traffic between spokes, to on-premises and to the internet.
4. NSGs on every subnet, with ASGs for role-based rules.
5. Private endpoints for PaaS services, with public access disabled.
6. Logs from all of these in Log Analytics and Microsoft Sentinel. See [Monitor](../08-Management-Governance/00-monitor.md).
