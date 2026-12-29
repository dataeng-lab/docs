# Virtual Networks (VNet)

A virtual network is your private network in Azure: an address space split into subnets, where VMs, private endpoints and VNet-integrated services get private IPs. VNets let you isolate workloads, filter traffic, control routing and connect to other VNets or your on-premises network.

## Basics

- A VNet belongs to **one region and one subscription**. It can't span regions; use peering to connect VNets across regions.
- **Address space:** one or more private CIDR ranges, such as `10.1.0.0/16`. Plan them so they don't overlap with other VNets or on-premises networks you may connect later.
- **Subnets** divide the address space. Azure reserves **5 IPs** in every subnet (network address, gateway, two for DNS, broadcast).
- A subnet spans all availability zones of the region (unlike AWS, where a subnet lives in one AZ). You pick the zone per resource, not per subnet.
- Some services need a **dedicated subnet** with a fixed name or delegation: `GatewaySubnet` (VPN/ExpressRoute gateways), `AzureFirewallSubnet`, `AzureBastionSubnet`, and delegated subnets for App Service VNet integration or Container Apps.
- Traffic between resources in the same VNet is allowed by default.

## Network security groups (NSGs)

An NSG is a set of allow/deny rules that filters traffic to and from resources in a VNet.

- Rules match source, destination, port and protocol, and have a **priority from 100 to 4096**. The lowest number that matches wins, and evaluation stops there.
- **Stateful:** if inbound traffic is allowed, the reply is allowed automatically.
- **Default rules** (priority 65000 and up, can't be deleted but can be overridden): allow traffic inside the VNet, allow the Azure load balancer's health probes, deny all other inbound; allow outbound to the VNet and the internet.
- Attach an NSG to a **subnet**, a **network interface**, or both. With both, inbound traffic must pass the subnet NSG and then the NIC NSG (the reverse for outbound). Using subnet NSGs only is simpler.
- **Service tags** stand for Microsoft-managed IP ranges, e.g. `Storage`, `AzureCloud`, `Internet`, `VirtualNetwork`, so you don't maintain IP lists.
- **Application security groups (ASGs)** group VMs by role (`web`, `db`). Write rules like "allow `web` to `db` on 1433" instead of listing IPs; a new VM just joins the ASG.

## Routing

- Azure adds **system routes**: traffic within the VNet, to peered VNets, to on-premises through a gateway, and to the internet.
- **User-defined routes (UDRs)** in a **route table** override them. Associate the route table with one or more subnets.
- Next hop types: *Virtual appliance* (an IP, e.g. Azure Firewall or a third-party firewall), *Virtual network gateway*, *Virtual network*, *Internet*, *None* (drop).
- Typical use: send `0.0.0.0/0` from spoke subnets to a firewall in the hub, so all outbound traffic is inspected.

## VNet peering

- Connects two VNets so resources talk over private IPs, as if on one network. Works within a region and across regions (global peering), and across subscriptions and tenants.
- Traffic stays on the Microsoft backbone, never the public internet. Data transfer over peering is billed.
- **Not transitive:** if A peers with B and B with C, A can't reach C unless you peer A and C or route through a hub firewall or a Virtual WAN hub.
- Address spaces can't overlap.
- **Gateway transit** lets peered spokes use the hub's VPN or ExpressRoute gateway.

## Service endpoints vs private endpoints

| | Service endpoint | Private endpoint |
|---|---|---|
| What it does | Sends subnet traffic to a PaaS service (Storage, SQL...) over the Azure backbone, and lets the service firewall allow that subnet | Puts a network interface with a **private IP** for one specific resource (e.g. one storage account) in your subnet, through Private Link |
| Service's public endpoint | Still exists; you restrict it to your subnet | Can be disabled completely |
| Reachable from on-premises or peered VNets | No | Yes |
| DNS | No change | Needs a **private DNS zone** (e.g. `privatelink.blob.core.windows.net`) so the name resolves to the private IP |
| Cost | Free | Per hour and per GB |

Private endpoints are the usual choice for production. **Private Link service** is the other side: it lets you expose your own service (behind a Standard Load Balancer) to other VNets or customers through their private endpoints.

## Outbound internet access

:::note
New VNets created with API versions released after March 31, 2026 get **private subnets by default** (`defaultOutboundAccess` set to false). VMs in them can't reach the internet until you add an explicit outbound method. Existing VNets keep the old behavior unless you make a subnet private.
:::

Explicit outbound options, in order of preference:

1. **NAT Gateway** on the subnet: static public IPs, scales to many connections, no inbound exposure. The recommended default.
2. **Load Balancer outbound rules:** outbound through a Standard Load Balancer's public IP.
3. **Public IP on the VM:** gives inbound exposure too, so only when the VM really needs it.
4. All traffic through **Azure Firewall** or another appliance via a UDR, which then uses its own public IP.

Public IPs are **Standard SKU** only: Basic SKU public IPs were retired on September 30, 2025 (except those attached to Application Gateway v1, which itself retired in April 2026). Standard IPs are secure by default (closed until an NSG allows traffic) and can be zone-redundant.

## DNS

- **Azure-provided DNS** resolves names inside a VNet by default.
- **Azure DNS public zones** host your public domains.
- **Private DNS zones** resolve names for private endpoints and your internal names. Link the zone to every VNet that needs it.
- **Private DNS Resolver** lets on-premises servers resolve Azure private zones (inbound endpoint) and lets Azure forward queries to on-premises DNS (outbound endpoint), without running DNS VMs.

## Network Watcher

Diagnostics for VNets: connection troubleshoot, IP flow verify, next hop, packet capture, and flow logs. **VNet flow logs** replace the older NSG flow logs for recording traffic.

## Planning tips

- Use a large address space per VNet (a `/16` is common) and leave room for new subnets.
- Keep a central record of address ranges across regions and on-premises.
- Use a hub-spoke layout for anything beyond a single app. See [Hybrid connectivity](./02-hybrid-connectivity.md) and [Network security](./03-network-security.md).
