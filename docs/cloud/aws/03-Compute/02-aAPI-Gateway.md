# API Gateway

- Managed service to create, publish, maintain, monitor and secure APIs

## Endpoint Types

- **Edge-Optimized (default)**
  - Requests go through CloudFront edge locations (better latency)
  - The API Gateway itself still lives in one region
- **Regional**
  - For clients in the same region
  - Can be combined manually with CloudFront (more control over caching and distribution)
- **Private**
  - Reachable only from your VPC through an interface VPC endpoint (ENI)
