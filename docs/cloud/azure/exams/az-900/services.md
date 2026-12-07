## VMs

- IaaS
  - It's created from an image
  - Scale sets: manage a group of identical, load-balanced VMs
    - Can scale on demand or on a defined schedule
    - Automatically set up a load balancer to ensure that resources are being used efficiently
  - Availability sets: ensure VMs stagger updates, power and network connectivity, preventing from losing VMs
    - Update domain
    - Fault domain
      - Groups VMs by common power source and network switch
    - Split VMs across three fault domains

## Azure Desktop ??

## Azure container

- PaaS

## Azure Functions

- Event-driven
- Serverless
- Benefits
  - No infra management
  - Scalability
  - Pay for what you use
- Stateless (default) or stateful

## Azure App Service

- Supports Windows and Linux
- Automated deployment from GitHub, Azure DevOps and any Git repository
- Is an HTTP-based service for hosting web apps, RESTful APIs and mobile back ends

## Azure Virtual Network

- Enables resources to communicate
- Supports private and public endpoints
- Filter traffic
  - Network security groups (inbound and outbound rules)
  - Network virtual appliance: specialized VMs (running firewall, performing wide area network (WAN) optimization)
- Peering: enables connecting VNets
  - Network traffic between peered networks is private
  - Travels over the Microsoft backbone network
- User Defined Routes (UDR)
  - Allows controlling the routing table between subnets or between VNets

## Azure Virtual Private Network

- Uses encrypted tunnel
- Only one VPN gateway can be deployed in each virtual network
- VPN gateway
  - policy-based
  - route-based
  - both use pre-shared key as the only method of authentication

## Azure ExpressRoute

- Extends on-premise network to cloud over private connection
- ExpressRoute connections don't go over the public internet
