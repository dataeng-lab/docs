# CloudFront

- Is used as a **Content Delivery Network (CDN)**
- Takes content and copies it to different edge locations around the world
- For example if we have some videos (static content) and we want to share them around the world, share buckets, ...
- Components
  - **Origin**: the location where all of the original files are located. It can be **S3, EC2, ELB, Route 53**
  - **Edge location**: the location where content will be cached
  - **Distribution**: collection of Edge Locations which defines how cached content should behave
- **Lambda@Edge** is a feature of Amazon CloudFront that lets you run code closer to users of your application, which improves performance and reduces latency

## Content Delivery Network (CDN)

- Distributed network of servers which delivers web pages and content to users based on their geographical location, the origin of the webpage, and a content delivery server
