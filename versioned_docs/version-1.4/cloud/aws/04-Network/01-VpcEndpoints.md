# VPC Endpoints

A VPC endpoint lets resources in your VPC call AWS services over the AWS network, without an internet gateway, NAT gateway or public IP. You use them to keep traffic private, to meet compliance rules, and to avoid NAT data-processing charges.

![VPC endpoint](../01-Security/screenshots/endpoints.png)

## Gateway vs interface endpoints

| | Gateway endpoint | Interface endpoint (PrivateLink) |
|---|---|---|
| Services | S3 and DynamoDB only | Most AWS services, including S3, plus partner and your own services |
| How it works | Adds a route to the route tables you choose (target is a prefix list) | Creates an ENI with a private IP in each subnet you choose |
| Security group | No | Yes, attached to the ENI |
| DNS | Service's normal public DNS name, routed privately | Private DNS makes the normal service name resolve to the ENI's private IP |
| Reachable from on-premises or peered VPCs | No, only from inside the VPC | Yes, over VPN, Direct Connect or peering |
| Region | Same Region only | Same Region; cross-Region support is available for some services |
| Cost | Free | Per hour per AZ, plus per GB processed |

Which to pick for S3:

- Use the **gateway endpoint** for traffic from inside the VPC. It's free.
- Use an **interface endpoint** when on-premises clients or other VPCs need private access to S3.

## Endpoint policies

- A resource policy attached to the endpoint that limits what can go through it. Example: only allow access to your company's buckets, so nobody can copy data to a personal bucket through the endpoint.
- The default policy allows everything. IAM and bucket policies still apply on top.
- On the other side, an S3 bucket policy can require requests to come through a specific endpoint with the `aws:SourceVpce` condition.

## Exposing your own service (PrivateLink)

- Put your service behind a **Network Load Balancer** (or Gateway Load Balancer) and create an **endpoint service**.
- Consumers in other VPCs or accounts create an interface endpoint to it. They only see an ENI in their own subnet, not your network.
- Works even when CIDRs overlap, and traffic flows one way (consumer to provider). That makes it a cleaner choice than VPC peering for SaaS-style services.

## Gateway Load Balancer endpoints

- A third endpoint type that sends traffic to a fleet of virtual appliances (firewalls, intrusion detection) behind a Gateway Load Balancer.
- You set it as a route target so traffic is inspected before it reaches its destination.
