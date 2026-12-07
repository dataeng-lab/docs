# Elastic Load Balancer

- Routes the traffic to your instances that are healthy
- Must have at least two Availability Zones
- Cannot go cross-region. You must create one per region
- Can attach AWS Certificate Manager SSL certificates to any ELB for SSL

## Application Load Balancer

- Operates at **layer 7** of the OSI model
- Listener: checks for connection requests from clients, using the protocol and port you configure
- Rule
- Target Group
- Target
- Supports only HTTP, HTTPS and WebSocket

## Network Load Balancer

- Operates at layer 4
- Used where we need extreme performance
- Other use cases are where you need protocols not supported by Application Load Balancers
- It can decrypt traffic, but you will need to install the certificate on the load balancer
- Supports TCP and HTTP health checks

## Classic Load Balancer

- A 504 error means the gateway has timed out
- Need the IPv4 address of your end user: look for the X-Forwarded-For header

### Sticky Sessions

- Allows you to bind a user's session to a specific EC2 instance

### X-Forwarded-For

- Allows you to determine the user's IP
- X-Forwarded-For: get IP address
- X-Forwarded-Port: get the port
- X-Forwarded-Proto: get the protocol

### Deregistration Delay

- Allows load balancer to keep existing connections open if the EC2 instances are de-registered or become unhealthy

### Health Checks

- Communicates with instances to determine their state
- ELB does not terminate (kill) unhealthy instances. It will just redirect traffic to healthy instances

## Cross-Zone Load Balancer

- Each Load Balancer instance distributes evenly across all registered instances in all AZs
- ALB
  - Enabled by default (can be disabled at the Target Group level)
  - No charges for inter AZ data
- NLB and GLB
  - Disabled by default
  - You pay charges for inter AZ data if enabled
- CLB
  - Disabled by default
  - No charges for inter AZ data

## Auto Scaling Group

- Scale out (add EC2 instances) to match an increased load
- Scale in (remove EC2 instances) to match a decreased load
