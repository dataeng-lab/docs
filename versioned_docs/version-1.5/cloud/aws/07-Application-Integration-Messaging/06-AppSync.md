# AWS AppSync

AppSync is a managed **GraphQL** API service with built-in real-time updates. A client sends one query and gets back exactly the fields it asked for, even if the data comes from several backends. It's mostly used for web and mobile front ends.

## Building blocks

- **Schema**: types, queries, mutations and subscriptions.
- **Data sources**: DynamoDB, Lambda, Aurora (through the RDS Data API), OpenSearch, any HTTP endpoint, EventBridge.
- **Resolvers**: connect a schema field to a data source. Write them in JavaScript (recommended) or VTL. Pipeline resolvers chain several functions.

## Real-time

- **GraphQL subscriptions**: clients get pushed changes over WebSockets when a mutation runs.
- **AppSync Events**: a separate pub/sub API over WebSockets for broadcasting events to many clients, without needing a GraphQL schema.

## Security

Authorization modes, and you can combine several on one API:

- API key (public or prototype APIs)
- Amazon Cognito user pools
- IAM
- OpenID Connect
- Lambda authorizer (custom logic)

Add AWS WAF in front for rate limiting and IP rules.

## Other features

- **Caching**: server-side cache per resolver or per API.
- **Merged APIs**: combine APIs owned by different teams into one endpoint.
- **Private APIs**: reachable only from a VPC through an interface endpoint.

## AppSync or API Gateway?

- GraphQL, many data sources behind one query, real-time subscriptions: AppSync.
- REST or HTTP APIs, usage plans and API keys, request validation: [API Gateway](../03-Compute/02-API-Gateway.md).
