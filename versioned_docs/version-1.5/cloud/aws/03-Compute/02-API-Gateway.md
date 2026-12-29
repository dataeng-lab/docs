# API Gateway

API Gateway is a managed front door for APIs. It receives HTTP or WebSocket requests, handles authentication, throttling and request validation, and passes the request to a backend: usually Lambda, but also any HTTP endpoint or AWS service. Use it to expose serverless backends without running a web server.

## API types

| | REST API | HTTP API | WebSocket API |
|---|---|---|---|
| Use it for | APIs that need the full feature set | Simple, cheap, low-latency APIs (Lambda or HTTP proxies) | Two-way, real-time messaging (chat, live dashboards) |
| Cost | Higher | About 70 % cheaper | Per message and per connection minute |
| Auth | IAM, Cognito, Lambda authorizer, API keys | IAM, JWT (Cognito or any OIDC provider), Lambda authorizer | IAM, Lambda authorizer |
| Extras | Caching, request validation and transformation, usage plans, WAF, private endpoints, X-Ray | Automatic deployments, built-in CORS | Routes on a message attribute (`$connect`, `$disconnect`, `$default`) |

Pick HTTP API by default. Switch to REST API when you need caching, usage plans, WAF, private endpoints or request transformation.

## Endpoint types (REST APIs)

- **Edge-optimized (default)**: requests go through CloudFront edge locations, which lowers latency for clients around the world. The API itself still lives in one Region.
- **Regional**: for clients in the same Region. You can put your own CloudFront distribution in front, which gives you more control over caching.
- **Private**: reachable only from your VPC through an interface VPC endpoint.

## Integrations

- **Lambda proxy**: the whole request goes to the function, and the function returns the status, headers and body. The most common setup.
- **HTTP**: forwards to any public HTTP endpoint.
- **AWS service**: calls an AWS API directly, without a Lambda in between (for example putting a message on SQS or an item in DynamoDB).
- **Mock**: API Gateway returns a fixed response, which is useful for tests and CORS preflight requests.
- **VPC link**: reaches private resources (an NLB or ALB, or Cloud Map services for HTTP APIs) inside a VPC.

## Security

- **IAM**: callers sign requests with SigV4. Good for service-to-service calls inside AWS.
- **Cognito user pools / JWT authorizers**: validate tokens from your user directory.
- **Lambda authorizer**: your own function checks a token or header and returns an IAM policy. The result can be cached.
- **Resource policies** (REST): restrict access to accounts, IP ranges or VPC endpoints.
- **API keys and usage plans** set per-client quotas and throttling. They are **not** authentication, because keys are easy to leak. Always combine them with one of the methods above.
- Attach **AWS WAF** (REST APIs) to filter malicious requests.

## Stages and deployment

- A REST API change goes live only when you **deploy** it to a **stage** (`dev`, `prod`). Each stage has its own URL, settings and **stage variables**.
- **Canary deployments** send a percentage of a stage's traffic to the new deployment.
- HTTP APIs can deploy automatically on every change.

## Limits and behaviour

- Integration timeout: **29 seconds** by default. For longer work, return immediately and process asynchronously (SQS or Step Functions).
- Payload: **10 MB** maximum.
- Throttling: **10,000 requests per second** steady with a **5,000** burst per account per Region by default, shared by all APIs. You can set lower limits per stage, method or client.
- **Caching** (REST): responses cached per stage, with a TTL of 300 s by default and up to 3,600 s. Billed per hour by cache size.
- Logs and metrics go to CloudWatch. REST APIs can also be traced with X-Ray.
