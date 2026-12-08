# Virtual Private Cloud (VPC)

A VPC is your own isolated network inside an AWS Region. You choose its IP range, split it into subnets, and decide what can reach the internet, other VPCs or your data center. Almost everything that isn't fully serverless (EC2, RDS, EKS, Lambda in a VPC) runs inside one.

![VPC architecture](./img/archi.png)

![VPC with public and private subnets](../images/network-archi.png)

## CIDR and the default VPC

- A VPC lives in one Region and spans all its AZs.
- IPv4 block size: between `/16` (65,536 addresses) and `/28` (16 addresses). You can add secondary CIDR blocks later.
- Use private ranges (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`) and plan them so they don't overlap with other VPCs or on-premises networks. Overlaps block peering and VPN routing later.
- AWS reserves **5 addresses in every subnet**: the network address, `.1` (VPC router), `.2` (DNS), `.3` (reserved for future use) and the broadcast address. A `/28` therefore gives you 11 usable IPs.
- Every Region has a **default VPC** (`172.31.0.0/16`) with one public subnet per AZ. Fine for experiments; build your own for anything real.
- IPv6: you can attach an Amazon-provided `/56` (or bring your own). Subnets get `/64`s. All IPv6 addresses are public, so use an egress-only internet gateway to block inbound traffic.

## Subnets

- A subnet is a slice of the VPC's CIDR and lives in **exactly one AZ**. Spread subnets across AZs for high availability.
- "Public" or "private" isn't a setting. It depends on the route table:
  - **Public subnet:** its route table has a route `0.0.0.0/0 → internet gateway`.
  - **Private subnet:** no route to the internet gateway. Outbound internet, if needed, goes through a NAT gateway.
- Instances in a public subnet also need a public IPv4 or Elastic IP to be reachable from the internet. "Auto-assign public IPv4" is a subnet setting.

## Internet gateway (IGW)

- Lets resources with a public IP reach the internet and be reached from it.
- One IGW per VPC, one VPC per IGW. Horizontally scaled and highly available, no bandwidth limit to manage.
- Does 1:1 NAT between an instance's private IP and its public IP. The instance itself only ever sees its private IP.
- Attaching an IGW does nothing on its own: you also need a route to it in the subnet's route table.

## Route tables

- Each subnet is associated with exactly one route table. Subnets without an explicit association use the VPC's **main** route table.
- Every route table has a **local** route for the VPC CIDR that you can't delete: all subnets in a VPC can reach each other (subject to security groups and NACLs).
- When several routes match, the most specific one wins (longest prefix match).
- Common targets: IGW, NAT gateway, VPC peering connection, transit gateway, virtual private gateway, gateway VPC endpoint.
- Tip: leave the main route table private and create custom ones for public subnets, so a new subnet is never public by accident.

## NAT gateway

Gives instances in private subnets outbound access to the internet (patches, external APIs) without letting the internet connect in.

- Managed by AWS. You create it **in a public subnet** and give it an Elastic IP. Private subnets route `0.0.0.0/0` to it.
- Lives in one AZ. For HA, create one NAT gateway per AZ and point each AZ's private route table at its local one. That also avoids cross-AZ data charges.
- Scales automatically up to 100 Gbps.
- No security group on the NAT gateway itself; filter with NACLs and the instances' security groups.
- Billed per hour plus per GB processed. On busy workloads the per-GB charge adds up: use gateway endpoints for S3 and DynamoDB traffic instead of sending it through NAT.
- A **NAT instance** (an EC2 instance doing NAT) is the old approach. You manage scaling, failover and patching yourself, and must disable the source/destination check.

## Security groups vs network ACLs

| | Security group | Network ACL |
|---|---|---|
| Attached to | ENI (instance, RDS, Lambda in VPC, etc.) | Subnet |
| Rules | Allow only | Allow and deny |
| State | **Stateful**: return traffic is allowed automatically | **Stateless**: return traffic needs its own rule |
| Evaluation | All rules are evaluated together | Rules evaluated in number order, first match wins |
| Default | New SG: no inbound, all outbound allowed | Default NACL allows everything; a new custom NACL denies everything |
| Can reference | CIDRs, other security groups, prefix lists | CIDRs only |

Security group details:

- Up to 5 security groups per ENI by default (quota can be raised to 16).
- Referencing another SG instead of an IP range is the usual way to say "the app tier can reach the database tier" without hard-coding IPs.
- Changes apply immediately, including on running instances.

Network ACL details:

- One NACL per subnet; one NACL can be shared by many subnets.
- Because NACLs are stateless, allow the **ephemeral port range** (`1024-65535`) for return traffic, or connections will hang.
- Use NACLs for coarse subnet-wide rules, mostly to block a specific IP range. Do the fine-grained work in security groups.

## VPC peering

- Private connection between two VPCs, in the same or different accounts and Regions. Traffic stays on the AWS network; inter-Region traffic is encrypted.
- **No transitive routing:** if A peers with B and B with C, A can't reach C through B. You need a direct A–C peering.
- CIDRs must not overlap.
- Add routes on both sides and open the security groups. You can reference a peer VPC's security group within the same Region.
- Fine for a few VPCs. For many, a full mesh gets unmanageable: use a transit gateway.

## Transit Gateway

- A regional hub that connects VPCs, VPNs and Direct Connect gateways. Each network attaches once instead of peering with every other one.
- Routes at layer 3 using its own route tables, which also let you segment traffic (for example, keep prod and dev VPCs apart).
- Supports transitive routing, inter-Region peering between transit gateways, and sharing across accounts with Resource Access Manager.
- Costs more than peering (per attachment-hour plus per GB), so peering still wins for two or three VPCs.

## VPC endpoints

Endpoints let resources in a private subnet reach AWS services (S3, DynamoDB, SQS, etc.) without going through the internet or a NAT gateway. See [VPC Endpoints](./01-VpcEndpoints.md).

## VPC Flow Logs

- Record metadata about IP traffic: source/destination IP and port, protocol, bytes, packets and whether it was ACCEPTed or REJECTed. They don't capture packet contents.
- Can be enabled for a VPC, a subnet or a single ENI.
- Delivered to CloudWatch Logs, S3 or Amazon Data Firehose. Query them with CloudWatch Logs Insights or Athena.
- Useful for debugging: a REJECT on inbound points at a security group or NACL; an inbound ACCEPT with an outbound REJECT usually means a stateless NACL is missing the return rule.

## Hybrid connectivity

| Option | What it is | Use it when |
|---|---|---|
| **Site-to-Site VPN** | IPsec tunnels over the internet between your customer gateway and a virtual private gateway or transit gateway. Each connection has **2 tunnels** for redundancy. | You need connectivity quickly, at modest bandwidth, and can live with internet variability. |
| **Client VPN** | Managed OpenVPN endpoint for individual laptops. | Remote users need access to the VPC. |
| **Direct Connect (DX)** | Private physical link from your data center to AWS through a DX location. **Dedicated** connections are 1, 10, 100 or 400 Gbps ports; **hosted** connections come in smaller sizes through an AWS partner. | You need steady bandwidth, predictable latency or lower data-transfer cost. Takes weeks to set up. |
| **VPN CloudHub** | Several sites connect by VPN to one virtual private gateway and can reach each other through it (hub and spoke). | Cheap connectivity between branch offices. |

Direct Connect notes:

- Traffic over DX is **not encrypted** by default. Use MACsec (on supported dedicated connections) or run a Site-to-Site VPN over DX.
- A **Direct Connect gateway** lets one DX connection reach VPCs in many Regions.
- For resilience, use two connections at two DX locations, or keep a Site-to-Site VPN as a backup path.

## Other pieces

- **Egress-only internet gateway:** the IPv6 equivalent of a NAT gateway. It allows outbound IPv6 connections and blocks inbound ones.
- **Bastion host:** an instance in a public subnet that you SSH into to reach private instances. Prefer **Systems Manager Session Manager**: no open inbound port, no SSH keys to manage, and every session is logged.
- **AWS Wavelength:** AWS compute placed inside telecom 5G networks, for ultra-low-latency mobile apps.

## Gotchas

- The VPC CIDR is hard to change later. Pick a range big enough and unique across your organization.
- A single NAT gateway is a single-AZ point of failure.
- NAT gateway data processing is a common surprise on the bill.
- If an instance can't reach the internet, check in order: route table, public IP, security group, NACL (both directions), and OS firewall.
