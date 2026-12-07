# Virtual Private Cloud (VPC)

![archi](./img/archi.png)

## Subnet

- Is a virtual firewall
- Always tied to one AZ (e.g. eu-west has 3 AZs => 3 subnets)
- Private by default

## Internet Gateway

- Lets resources in a VPC (e.g. EC2 instances) reach the internet
- Highly available, scales horizontally
- One IGW per VPC, and one VPC per IGW
- On its own, an IGW gives no internet access: it must be associated with the [Route Table](#route-table)
- Does **_Static Network Address Translation_** (private IP to public IP)

## Route Table

- Decides where network traffic goes in a VPC
- A VPC can have several route tables
- Each subnet is associated with exactly one route table; with no explicit association, it uses the main route table
- Controls how the VPC Router forwards traffic leaving a subnet

## Security group

- Only **_allow_** rules (open ports); rules are permissive
- Linked to instances
- **Stateful**
- The default SG can't be deleted
- Up to five SGs per instance
- Can allow traffic from:
  - An IP range or a single IP address
  - Another security group
- Limits
  - Up to 10000 SGs per region (default 2500)
  - 60 inbound and outbound rules per SG
  - 16 SGs per Elastic Network Interface

## Network Access Control Lists (NACLs)

- Optional firewall layer controlling traffic in and out of one or more subnets
- Used to **block** specific IP addresses or ranges
- Has both **_allow_** and **_deny_** rules
- One NACL can cover many subnets, but a subnet has only one NACL
- **Stateless**
- The default rule can't be updated

## VPC Peering

- Connects two VPCs through a direct route over the private network, using private IP addresses
- Instances behave as if they were in the same VPC
- Works cross-account and cross-region
- No transitive peering
- No overlapping CIDR ranges
- Data is encrypted

## NAT Gateway

- Lets a private subnet reach the internet
- One direction only: private subnet **==>** internet
- Redundant within an AZ
- Bandwidth starts at 5 Gbps and currently scales to 45 Gbps
- No patching needed
- Not associated with a Security Group
- Gets a public IP address automatically

## VPC Endpoints (AWS PrivateLink)

- Reach AWS services privately from a private subnet: no public IP, IGW, NAT Gateway, VPC Peering or Route Tables needed
- Two types
  - Interface endpoints
  - Gateway endpoints (S3 and DynamoDB)
- Must be used with Network Load Balancer & ENI

## VPC Flow logs

- Capture IP traffic info in and out of network interfaces in a VPC
- Can be created for a VPC, a subnet or a network interface
- Track the logs
- Can't be tagged like other resources
- Contain source and destination IP addresses

## Difference between Security Groups and NACLs

- SGs attach to a specific resource; NACLs attach to a subnet
- SGs can't explicitly deny; NACLs can
- SGs are stateful; NACLs are stateless

## Direct Connect (DX)

- Dedicated network connection from on-premise to AWS
- Two types
  - Dedicated connection ??
  - Hosted connection ??
- Useful for high-throughput workloads and when you need a stable, reliable, secure connection

## Site-To-Site (VPN Connection)

- Uses IPSec for **encrypted** connectivity between your intranet and Amazon VPC over the internet
- Set up in minutes. Good if you need it now, have low-to-modest bandwidth needs and can live with the variability of internet-based connectivity
- **Customer Gateway**: on the on-premise side
- **Virtual Private Gateway**: on the AWS side

## AWS Wavelength

- Embeds AWS compute and storage inside 5G networks: mobile edge computing for building, deploying and scaling ultra-low-latency apps

## Bastion (Jumpbox)

- SSH access to a private subnet

## Endpoints

### Interface Endpoints

- **Elastic Network Interfaces (ENI)** with a private IP address
- Entry point for traffic going to a supported service

### Gateway Endpoints

- Target for a specific route in the route table
- Only **DynamoDB** and **S3**

## CloudHub

- Connects multiple sites
- Low cost, easy to manage
- Runs over the public network, but all traffic between the Customer Gateway and AWS VPN CloudHub is encrypted

## Transit Gateway

- Connects VPCs and on-premise networks through one central hub (single gateway)
- Scales elastically with traffic volume
- Routes at **layer 3**: packets go to a next-hop attachment based on their destination IP

## Egress-only Internet Gateway

- IPv6 only
- Like a NAT Gateway, but for IPv6
