# Elastic Load Balancer

- Routes traffic to healthy instances only
- Needs at least two Availability Zones
- No cross-region: create one per region
- Attach AWS Certificate Manager SSL certificates to any ELB for SSL

## Application Load Balancer

- **Layer 7** of the OSI model
- Listener: checks for client connection requests on the protocol and port you configure
- Rule
- Target Group
- Target
- Only HTTP, HTTPS and WebSocket

## Network Load Balancer

- **Layer 4**
- For extreme performance, or protocols the ALB doesn't support
- Can decrypt traffic, but the certificate must be installed on the load balancer
- TCP and HTTP health checks

## Classic Load Balancer

- 504 error: the gateway timed out
- Need the end user's IPv4 address? Look at the X-Forwarded-For header

### Sticky Sessions

- Binds a user's session to a specific EC2 instance

### X-Forwarded-For

- Tells you the user's IP
- X-Forwarded-For: IP address
- X-Forwarded-Port: port
- X-Forwarded-Proto: protocol

### Deregistration Delay

- Keeps existing connections open when EC2 instances are deregistered or become unhealthy

### Health Checks

- Polls instances to find their state
- ELB doesn't terminate unhealthy instances; it just sends traffic to healthy ones

## Cross-Zone Load Balancer

- Each load balancer instance spreads traffic evenly across all registered instances in all AZs
- ALB
  - Enabled by default (can be disabled at the Target Group level)
  - No charge for inter-AZ data
- NLB and GLB
  - Disabled by default
  - Inter-AZ data is charged if enabled
- CLB
  - Disabled by default
  - No charge for inter-AZ data

## Auto Scaling Group

- Scale out (add EC2 instances) when load goes up
- Scale in (remove EC2 instances) when load goes down
