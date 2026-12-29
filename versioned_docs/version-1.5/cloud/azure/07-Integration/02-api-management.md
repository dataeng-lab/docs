# API Management

API Management (APIM) puts a managed gateway in front of your APIs, wherever they run (App Service, Functions, AKS, on-premises). It handles authentication, rate limits, transformations, versioning and documentation in one place, so each backend doesn't reimplement them.

## Components

- **Gateway:** receives API calls, applies policies, forwards to the backend, and logs the call.
- **Management plane:** where you define APIs, products, policies and users (portal, ARM/Bicep, CLI).
- **Developer portal:** a generated, customizable website where API consumers read docs, try calls and get subscription keys.

## Concepts

- **API:** a set of operations mapped to a backend. Import from OpenAPI, WSDL, Functions, App Service, Logic Apps, or define by hand. REST, SOAP, GraphQL, WebSocket and gRPC are supported (depending on tier).
- **Product:** a bundle of APIs published to consumers, with its own terms and limits (e.g. "Free" and "Premium" products).
- **Subscription:** gives a consumer a key for a product or API, sent in the `Ocp-Apim-Subscription-Key` header. Keys identify callers; they're not strong authentication on their own.
- **Versions** (`/v1`, `/v2`) for breaking changes, and **revisions** for non-breaking changes you can test before making them current.
- **Named values** store configuration and secrets (backed by Key Vault).

## Policies

Policies are XML statements that run on each request, in four sections: `inbound` (before the backend), `backend`, `outbound` (on the response) and `on-error`. They can be set at global, product, API or operation scope.

Common policies: validate a JWT, rate limit, quota, cache responses, rewrite URLs, set or remove headers, transform XML to JSON, mock responses, call another service.

```xml
<policies>
  <inbound>
    <base />
    <validate-jwt header-name="Authorization" failed-validation-httpcode="401">
      <openid-config url="https://login.microsoftonline.com/<tenant-id>/v2.0/.well-known/openid-configuration" />
      <audiences>
        <audience>api://orders-api</audience>
      </audiences>
    </validate-jwt>
    <rate-limit-by-key calls="100" renewal-period="60"
                       counter-key="@(context.Request.IpAddress)" />
  </inbound>
  <backend>
    <base />
  </backend>
  <outbound>
    <base />
  </outbound>
  <on-error>
    <base />
  </on-error>
</policies>
```

This rejects requests without a valid Entra ID token for the API and limits each client IP to 100 calls per minute.

## Tiers

| Tier | Notes |
|---|---|
| Consumption | Serverless, pay per call, scales automatically. No developer portal, fewer features |
| Developer | All features but no SLA. For dev/test only |
| Basic, Standard | Production, shared features, no VNet injection |
| Premium | Multi-region deployment, availability zones, VNet injection, self-hosted gateways included |
| Basic v2, Standard v2, Premium v2 | Newer platform: faster to deploy and scale. Standard v2 supports outbound VNet integration; Premium v2 adds full VNet isolation |

## Networking and deployment

- **VNet options:** external (gateway public, backends private), internal (gateway reachable only inside the VNet, often behind Application Gateway with WAF), or private endpoint for inbound.
- **Self-hosted gateway:** a container you run on-premises or in another cloud, managed from Azure, so calls to local backends stay local.
- Treat the APIM configuration as code (APIOps: export to Git, deploy with pipelines or Bicep).

## AI gateway

APIM can sit in front of Azure OpenAI and other model endpoints to enforce per-consumer **token limits**, log token usage, cache semantically similar prompts, and load balance across several model deployments.

## Gotchas

- The classic Premium tier is expensive and slow to provision (tens of minutes). Check whether a v2 tier fits first.
- Policies run on every request: heavy transformations add latency.
- Subscription keys leak easily. Combine them with OAuth (JWT validation) for anything sensitive.
