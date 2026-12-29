# Hybrid connectivity

These services connect Azure VNets to your offices, datacenters and remote users. VPN Gateway sends encrypted traffic over the internet, ExpressRoute uses a private circuit, Virtual WAN manages both at scale, and Bastion gives admin access to VMs without a VPN.

## VPN Gateway

An Azure-managed VPN endpoint deployed into a VNet's `GatewaySubnet`.

- **Site-to-site (S2S):** IPsec/IKE tunnel between an on-premises VPN device and Azure.
- **Point-to-site (P2S):** individual users connect from their laptops. Protocols: OpenVPN, IKEv2, SSTP.
- **VNet-to-VNet:** IPsec between two VNets (peering is usually simpler and faster).
- **Route-based** gateways (the recommended type) support BGP, multiple tunnels and P2S. **Policy-based** gateways are limited to one S2S tunnel and exist for older devices.
- **Active-active** mode runs two gateway instances with two tunnels for higher availability. Zone-redundant SKUs (`VpnGw1AZ` to `VpnGw5AZ`) survive a zone failure.
- SKUs (VpnGw1 to VpnGw5) set bandwidth and tunnel limits.
- **Authentication:**
  - S2S uses a pre-shared key (or certificates through custom IPsec policies).
  - P2S uses Azure certificates, **Entra ID** (OpenVPN only, works with MFA and Conditional Access) or RADIUS.
- One VPN gateway per VNet. It can sit next to an ExpressRoute gateway in the same `GatewaySubnet`.
- Throughput depends on the internet path; latency isn't guaranteed.

## ExpressRoute

A private, dedicated connection between your network and Microsoft, set up through a connectivity provider (or directly with ExpressRoute Direct).

- Traffic doesn't cross the public internet, giving more predictable latency and higher bandwidth (circuits up to 10 Gbps through providers, 10 or 100 Gbps with ExpressRoute Direct).
- **Not encrypted by default.** Add **MACsec** (ExpressRoute Direct) or run an **IPsec VPN over ExpressRoute** if you need encryption.
- **Peering types:** *private peering* reaches your VNets; *Microsoft peering* reaches Microsoft public services (Microsoft 365, public endpoints of Azure PaaS).
- **Circuit SKUs:** *Local* (only regions near the peering location, no egress charge), *Standard* (regions in the same geopolitical area), *Premium* (all regions globally, more routes and VNet links).
- **Global Reach** connects two on-premises sites through their ExpressRoute circuits.
- **FastPath** sends traffic straight to VMs, bypassing the gateway, for the highest performance.
- **Resilience:** each circuit has two connections to two Microsoft edge routers, so always configure both. For maximum resilience, use circuits at **two different peering locations**, or a VPN as a backup path.
- You still need an **ExpressRoute gateway** in the VNet (except with Virtual WAN).

| | VPN Gateway | ExpressRoute |
|---|---|---|
| Path | Internet | Private circuit |
| Encryption | IPsec, always | Not by default |
| Bandwidth | Up to a few Gbps | Up to 100 Gbps |
| Setup | Minutes | Weeks (provider) |
| Cost | Low | Higher (circuit + provider + gateway) |

## Hub-spoke topology

The usual layout once you have more than a couple of VNets:

- A **hub** VNet holds shared services: the VPN/ExpressRoute gateway, Azure Firewall, Bastion, DNS resolvers.
- **Spoke** VNets hold workloads and peer with the hub, using gateway transit to reach on-premises.
- Spokes reach each other through the hub firewall (UDRs), because peering is not transitive. See [Virtual networks](./00-vnet.md).
- Benefits: one place for security and connectivity, workloads isolated from each other, cheaper than a gateway per VNet.

## Virtual WAN

A Microsoft-managed hub-and-spoke service. Instead of building hub VNets yourself, you create **virtual hubs** in each region and connect VNets, branches (S2S VPN, SD-WAN), remote users (P2S) and ExpressRoute to them.

- Hubs in the same Virtual WAN are connected to each other automatically, so traffic can go branch to branch, branch to VNet, and VNet to VNet across regions.
- **Basic** supports only S2S VPN. **Standard** adds ExpressRoute, P2S, VNet-to-VNet transit through the hub and Azure Firewall in the hub ("secured virtual hub").
- Good for large, multi-region networks with many branches. For a few VNets in one region, a self-built hub VNet gives more control.

## Azure Bastion

- Managed jump host: connect to VMs over RDP or SSH from the Azure portal or a native client, over TLS on port 443.
- VMs need no public IP, and you don't open 3389/22 to the internet.
- Deployed in a dedicated `AzureBastionSubnet` (or as the Developer SKU without a subnet, for dev/test).
- SKUs: Developer, Basic, Standard (native client, file transfer, scaling, reach peered VNets), Premium (session recording, private-only deployment).
- Pairs well with just-in-time access and Entra ID login on the VMs.
