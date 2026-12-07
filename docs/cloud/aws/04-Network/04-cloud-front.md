# CloudFront

- Is used as a **Content Delivery Network (CDN)**
- Takes content and copies it to different edge locations around the world
- For example if we have some videos (static content) and we want to share them around the world, share buckets, ...
- Components
  - **Origin**: the location where all of the original files are located. It can be **S3, EC2, ELB**
  - **Edge location**: the location where content will be cached
  - **Distribution**: collection of Edge Locations which defines how cached content should behave
- **Lambda@Edge** is a feature of Amazon CloudFront that lets you run code closer to users of your application, which improves performance and reduces latency

## Content Delivery Network (CDN)

- Distributed network of servers which delivers web pages and content to users based on their geographical location, the origin of the webpage, and a content delivery server

## Origins

- S3 Buckets
  - For distributing files and caching them at the edge
  - Enhanced security with CloudFront **Origin Access Control (OAC)**
- Custom Origin (HTTP)
  - Application Load Balancer
  - EC2 instance
  - S3 website (must first enable the bucket as a static S3 website)
  - Any HTTP backend

## CloudFront vs S3 Cross-Region Replication

- CloudFront
  - Global Edge network
  - Files are cached for TTL (maybe a day)
  - Great for static content that must be available everywhere
- S3 Cross-Region Replication
  - Must be set up for each region you want replication to happen
  - Files are updated in near real-time
  - Read-only
  - Great for dynamic content that needs to be available at low latency in a few regions

## Pricing

- The cost of data out per edge location varies
- Three price classes
  - **Price Class All:** all regions - best performance
  - **Price Class 200:** most regions, but excludes the most expensive regions
  - **Price Class 100:** only the least expensive regions

## Cache Invalidation

- In case you update the back-end origin, CloudFront doesn't know about it and will only get the refreshed content after
  the TTL has expired
- However, you can force an entire or partial cache refresh (thus bypassing the TTL) by performing a CloudFront invalidation
- You can invalidate all files (`*`) or a special path (`/pathname/*`)
