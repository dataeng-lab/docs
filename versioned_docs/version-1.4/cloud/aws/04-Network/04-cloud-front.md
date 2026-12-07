# CloudFront

- AWS's **Content Delivery Network (CDN)**: a distributed network of servers that delivers web pages and content to users based on their geographic location, the origin of the webpage and a content delivery server
- Copies content to edge locations around the world
- E.g. sharing videos (static content) or buckets worldwide
- Components
  - **Origin**: where the original files live (see [Origins](#origins))
  - **Edge location**: where content is cached
  - **Distribution**: collection of edge locations that defines how cached content behaves
- **Lambda@Edge**: runs your code closer to your users, for better performance and lower latency

## Origins

- The origin can be **S3, EC2, ELB**
- S3 buckets
  - Distribute files and cache them at the edge
  - Better security with CloudFront **Origin Access Control (OAC)**
- Custom origin (HTTP)
  - Application Load Balancer
  - EC2 instance
  - S3 website (enable the bucket as a static S3 website first)
  - Any HTTP backend

## CloudFront vs S3 Cross-Region Replication

- CloudFront
  - Global edge network
  - Files cached for the TTL (maybe a day)
  - Great for static content that must be available everywhere
- S3 Cross-Region Replication
  - Set up for each region you want to replicate to
  - Files updated in near real-time
  - Read-only
  - Great for dynamic content that needs low latency in a few regions

## Pricing

- Cost of data out varies per edge location
- Three price classes
  - **Price Class All:** all regions, best performance
  - **Price Class 200:** most regions, minus the most expensive ones
  - **Price Class 100:** only the cheapest regions

## Cache Invalidation

- CloudFront doesn't know when you update the origin; it only gets the new content once the TTL expires
- To force a full or partial refresh (bypassing the TTL), run a CloudFront invalidation
- Invalidate all files (`*`) or a specific path (`/pathname/*`)
