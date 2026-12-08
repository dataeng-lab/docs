# CloudFront

CloudFront is AWS's content delivery network (CDN). It caches your content in hundreds of edge locations so users get it from somewhere close, which cuts latency and takes load off your origin. It also works as a front door for dynamic content and APIs: TLS ends at the edge, traffic to the origin rides the AWS backbone, and you get Shield Standard DDoS protection and optional AWS WAF.

## Building blocks

- **Distribution:** your CloudFront configuration, with a domain like `d111111abcdef8.cloudfront.net`. Add your own domain with an ACM certificate (issued in `us-east-1`).
- **Origin:** where CloudFront fetches content it doesn't have cached.
- **Edge location:** where content is cached and served. Regional edge caches sit between edge locations and the origin to keep more content warm.
- **Cache behavior:** maps a path pattern (`/images/*`, `/api/*`) to an origin and settings such as allowed methods, protocol, cache policy and functions. One distribution can have many behaviors and origins.

## Origins

- **S3 bucket:** keep the bucket private and let only CloudFront read it with **Origin Access Control (OAC)**. OAC replaces the older Origin Access Identity (OAI) and also supports SSE-KMS and all Regions.
- **S3 static website endpoint:** treated as a custom HTTP origin. Use it when you need website redirects; otherwise prefer the bucket with OAC.
- **Custom origins:** ALB, EC2, API Gateway, MediaPackage, or any HTTP server, even outside AWS.
- **VPC origins:** CloudFront can reach an ALB, NLB or EC2 instance in a **private subnet**, so the origin has no public exposure at all.
- **Origin groups:** a primary and a secondary origin for failover on errors.
- **Origin Shield:** an extra cache layer in one Region that collapses requests from all edges, to protect the origin.

## Caching

- The **cache key** decides what counts as "the same object": by default the URL path and host. Adding headers, cookies or query strings to the key lowers the hit ratio, so only include what changes the response.
- **Cache policy:** cache key plus TTLs (minimum, default, maximum). The origin's `Cache-Control` headers are honoured within those bounds.
- **Origin request policy:** what to forward to the origin (headers, cookies, query strings) without adding it to the cache key.
- **Response headers policy:** adds headers like CORS or security headers (HSTS, CSP) to responses.
- Watch the **cache hit ratio** in CloudFront metrics. Low numbers usually mean the cache key is too wide.

## Invalidation

- CloudFront doesn't know when the origin changes. Content is refreshed only after its TTL expires.
- An **invalidation** removes objects from all edge caches early. Use a specific path (`/images/logo.png`) or a wildcard (`/images/*`, `/*`).
- The first 1,000 paths each month are free, then you pay per path. A wildcard counts as one path.
- Better habit: version your file names (`app.3f2a1c.js`) so new deployments don't need invalidations.

## Restricting access

- **Signed URLs:** grant access to one file (for example a paid video download).
- **Signed cookies:** grant access to many files without changing URLs (for example a whole members area or HLS video segments).
- Both are signed with a key from a **trusted key group** and carry an expiry, and optionally an IP range.
- **Geo restriction:** allow or block whole countries.
- **AWS WAF:** attach a web ACL to filter requests at the edge.
- **Field-level encryption:** encrypts specific form fields at the edge with a public key, so only the backend service that holds the private key can read them.

## Running code at the edge

| | CloudFront Functions | Lambda@Edge |
|---|---|---|
| Runtime | JavaScript | Node.js, Python |
| Runs at | Every edge location | Regional edge caches |
| Triggers | Viewer request and response | Viewer and origin request and response |
| Max run time | Under 1 ms | 5 s (viewer) or 30 s (origin) |
| Network or file system access | No | Yes |
| Typical use | Header changes, redirects, URL rewrites, simple token checks | Auth calls to external services, origin selection, generating responses |
| Cost | Much cheaper | Higher |

Also: **CloudFront KeyValueStore** gives CloudFront Functions a small, fast key-value lookup (for example a redirect table).

## Price classes

Data transfer out costs differ by edge location. You can trade reach for price:

- **Price Class All:** every edge location, best performance.
- **Price Class 200:** most locations, excludes the most expensive.
- **Price Class 100:** only the cheapest (North America, Europe, Israel).

Data transfer from AWS origins to CloudFront is free.

## CloudFront vs S3 Cross-Region Replication

| | CloudFront | S3 Cross-Region Replication |
|---|---|---|
| Reach | Global edge network | Only the Regions you replicate to |
| Freshness | Cached for the TTL | Copies within seconds to minutes |
| Writes | Reads from cache; writes go to the origin | Each replica bucket is a full copy |
| Best for | Static content that should be fast everywhere | Low-latency access to data in a few chosen Regions, DR, compliance |
