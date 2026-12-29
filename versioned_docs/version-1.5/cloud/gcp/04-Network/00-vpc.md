# VPC

A Virtual Private Cloud (VPC) network is your private network on Google Cloud: subnets, firewall rules, routes and the connections out to the internet, other networks and Google services. Every VM, GKE node and private service endpoint lives in one.

## Global network, regional subnets

- A VPC network is **global**: one network can have subnets in any region, and VMs in different regions talk over Google's backbone with internal IPs. No peering or transit gateway needed.
- **Subnets are regional** and span all zones in their region.
- This differs from AWS and Azure, where a VPC or VNet is tied to one region.

## Auto mode or custom mode

- **Auto mode** creates one subnet per region with predefined ranges from `10.128.0.0/9`. Fine for experiments.
- **Custom mode** lets you choose regions and IP ranges. Use it for anything real: auto-mode ranges overlap between networks, which breaks peering and hybrid connectivity.
- Every new project gets a `default` auto-mode network with permissive firewall rules. Delete it or lock it down.
- Subnets can have **secondary ranges**, used for GKE pods and services.

## Firewall rules

- Rules are defined on the network and applied to VMs. They are **stateful**: return traffic is allowed automatically.
- Each rule has a direction (ingress or egress), action (allow or deny), **priority** (0 to 65535, lower number wins), sources or destinations, and protocols/ports.
- Two **implied rules** you can't delete: deny all ingress and allow all egress, both at the lowest priority.
- **Targets:** all instances, instances with a **network tag**, or instances running as a **service account**. Service accounts are safer: anyone who can edit a VM can change its tags, but changing its service account needs extra permissions.
- **Firewall policies** group rules and apply them at the organization or folder level (hierarchical policies) or to networks (network policies). Use them for rules every project must follow.

## Routes

- **System routes:** a default route to the internet gateway and subnet routes for every subnet.
- **Custom static routes:** for example, send traffic through a firewall appliance.
- **Dynamic routes** are learned through BGP by **Cloud Router**, used by Cloud VPN and Interconnect. The network's dynamic routing mode (regional or global) decides whether routes learned in one region are used in others.

## Sharing and connecting networks

- **Shared VPC:** a **host project** owns the network, and **service projects** create resources in its subnets. Central teams manage networking and firewalls; application teams manage their own VMs and services. The usual setup in an organization.
- **VPC Network Peering:** connects two VPC networks, including across projects and organizations, using internal IPs. Not transitive (A-B and B-C doesn't give A-C), and ranges can't overlap.
- For many networks or hybrid hub-and-spoke designs, use Network Connectivity Center. See [Hybrid connectivity](./02-hybrid-connectivity.md).

## Reaching Google services privately

- **Private Google Access:** VMs without external IPs can reach Google APIs (Cloud Storage, BigQuery...) through Google's network. Enabled per subnet.
- **Private Service Connect (PSC):** a private endpoint (an internal IP in your subnet) for Google APIs, for managed services, or for a service published by another team or vendor.
- **Private Service Access:** a peering connection to Google's service producer network, used for private IPs on Cloud SQL, Memorystore and some other managed services. Allocate an IP range for it up front.

## Internet egress

- **Cloud NAT** gives VMs and GKE nodes without external IPs outbound internet access. It's managed, regional and not a VM you run. Inbound connections from the internet are not allowed through it.

## DNS

- **Cloud DNS** hosts public zones (your domains) and private zones visible only to chosen VPC networks.
- **Forwarding zones** and **DNS server policies** send queries to on-premises DNS, or let on-premises resolve Google Cloud private names.

## Monitoring

- **VPC Flow Logs** record a sample of network flows per subnet: source, destination, ports, bytes. Useful for troubleshooting and security analysis; mind the log volume and cost.
- **Network Intelligence Center** checks connectivity between endpoints and shows topology and firewall insights.

## Gotchas

- Plan IP ranges across all networks, peered networks, on-premises and GKE secondary ranges before you create anything. Ranges are hard to change later.
- A new firewall rule with priority 1000 and broad sources (`0.0.0.0/0`) is the most common security mistake. Use IAP for SSH instead of opening port 22.
