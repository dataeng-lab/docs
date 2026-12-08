# Hybrid connectivity

These services connect your VPC networks to on-premises data centers and other clouds. The choice comes down to bandwidth, latency, cost and whether traffic may cross the public internet.

## Cloud VPN

- IPsec tunnels over the internet between your VPC and a peer VPN gateway (on-premises, another cloud, or another VPC).
- **HA VPN:** a gateway with two interfaces and two IP addresses. Configured with two tunnels to the peer, it has a **99.99% SLA**. Uses **dynamic routing (BGP)** through Cloud Router.
- **Classic VPN** (single interface, static routing possible) is legacy. Use HA VPN for new setups.
- Each tunnel carries up to a few Gbps. Add tunnels for more bandwidth.
- Quick to set up and cheap, but throughput and latency depend on the internet.

## Cloud Interconnect

Private, high-bandwidth connections that don't cross the public internet.

- **Dedicated Interconnect:** a physical connection between your network and Google at a colocation facility. 10 Gbps or 100 Gbps circuits, bundled for more.
- **Partner Interconnect:** connection through a service provider, from 50 Mbps to 50 Gbps. Use it when you aren't in a Google colocation facility or need less than 10 Gbps.
- **VLAN attachments** connect the Interconnect to a Cloud Router in a VPC region.
- For the 99.99% SLA, use redundant connections in two metro areas, following Google's topology guides.
- Traffic is **not encrypted** by default. Use **MACsec** (on supported Dedicated connections) or run **HA VPN over Cloud Interconnect** for IPsec.
- Lower egress prices than internet egress, which matters for large data transfers.

## Cross-Cloud Interconnect

- A dedicated physical connection between Google Cloud and another cloud (AWS, Azure, Oracle Cloud, Alibaba Cloud), managed by Google. For multicloud architectures that move a lot of data.

## Network Connectivity Center

- A hub-and-spoke model: VPC networks, VPN tunnels, Interconnect attachments and router appliances are spokes attached to a hub.
- Gives transitive routing between spokes, which VPC peering doesn't, and can use Google's backbone to connect on-premises sites to each other.

## Choosing

| Need | Use |
|---|---|
| Quick, encrypted, low to moderate bandwidth | HA VPN |
| 10 Gbps or more, predictable latency, lower egress cost | Dedicated Interconnect |
| Private connection without being in a Google colocation facility | Partner Interconnect |
| Private link to another cloud | Cross-Cloud Interconnect |
| Many VPCs and sites with transitive routing | Network Connectivity Center |

Many companies run Interconnect as the main path with HA VPN as a backup, both advertising routes through Cloud Router.

See [VPC](./00-vpc.md) for routes, Cloud Router and DNS forwarding.
