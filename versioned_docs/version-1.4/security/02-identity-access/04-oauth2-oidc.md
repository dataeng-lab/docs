---
title: OAuth 2.0 & OpenID Connect
---

# OAuth 2.0 & OpenID Connect

![OAuth2 and OpenID Connect](../img/oauth2_openID.png)

- **OAuth 2.0** is an **authorization** framework. It lets a client get an **access token** to call an API on
  behalf of a user or of itself, without handling the user's password.
- **OpenID Connect (OIDC)** is an **authentication** layer on top of OAuth 2.0. It adds an **ID token** (a JWT)
  that says who the user is. "Sign in with Google/Microsoft/Okta" is OIDC.

Data engineers meet OAuth2 constantly: calling SaaS APIs (Salesforce, Google Analytics, HubSpot), authenticating
to Snowflake, Databricks, or Power BI with tokens, securing internal data APIs, and connecting Kafka with
SASL/OAUTHBEARER.

## Roles

| Role | Description | Example |
|---|---|---|
| **Resource owner** | The user who owns the data | The marketing manager |
| **Client** | The application requesting access | Your ingestion pipeline |
| **Authorization server** | Authenticates and issues tokens | Okta, Entra ID, Keycloak, Google |
| **Resource server** | The API that accepts tokens | Salesforce REST API, your data API |

## Endpoints

- **Authorization endpoint**: user-facing (browser). The user logs in and gives consent.
- **Token endpoint**: machine-to-machine. Exchanges a code, a refresh token, or client credentials for tokens.
- **JWKS endpoint**: publishes the public keys used to verify token signatures.
- **Discovery**: `/.well-known/openid-configuration` lists all of the above.

## Grant types (flows)

| Flow | Use it for | Notes |
|---|---|---|
| **Authorization Code + PKCE** | Web apps, SPAs, CLIs acting for a user | The recommended user flow. PKCE protects against code interception |
| **Client Credentials** | **Service-to-service, pipelines, batch jobs** | No user. The client authenticates with a secret or, better, a private key / certificate |
| **Refresh Token** | Getting a new access token without re-login | Long-lived. Store it as a secret |
| **Device Authorization** | CLIs and devices without a browser | User approves on another device |
| ~~Implicit~~ | — | **Deprecated**: tokens exposed in URLs |
| ~~Resource Owner Password~~ | — | **Deprecated**: the client handles the user's password |

### Client credentials in a pipeline

```python
import os, requests

resp = requests.post(
    "https://login.example.com/oauth2/token",
    data={
        "grant_type": "client_credentials",
        "client_id": os.environ["CLIENT_ID"],
        "client_secret": os.environ["CLIENT_SECRET"],   # injected from a secrets manager
        "scope": "orders.read",
    },
    timeout=10,
)
resp.raise_for_status()
token = resp.json()["access_token"]

orders = requests.get(
    "https://api.example.com/v1/orders",
    headers={"Authorization": f"Bearer {token}"},
    timeout=30,
)
```

Cache the token until shortly before `expires_in` instead of requesting a new one for every API call.

## Tokens

A token response contains:

```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIs...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "refresh_token": "8xLOxBtZp8...",
  "scope": "orders.read",
  "id_token": "eyJhbGciOiJSUzI1NiIs..."
}
```

- **Scopes** describe what the token may do (`orders.read`). Request the minimum.
- **Access tokens** are usually short-lived JWTs (5–60 minutes) or opaque strings.
- A **JWT** has three base64url parts, `header.payload.signature`. The payload holds **claims**: `iss` (issuer),
  `sub` (subject), `aud` (audience), `exp` (expiry), `scope`, plus custom claims such as groups.

### Validating a JWT (resource server side)

Always check: the signature (against the issuer's JWKS), `iss`, `aud`, `exp`/`nbf`, and the required scopes.
Never accept `alg: none`, and never trust a token you have only decoded without verifying it.

```python
import jwt  # PyJWT

jwks = jwt.PyJWKClient("https://login.example.com/.well-known/jwks.json")
key = jwks.get_signing_key_from_jwt(token)
claims = jwt.decode(token, key.key, algorithms=["RS256"],
                    audience="api://data-api", issuer="https://login.example.com/")
```

## Good practices

- Treat client secrets and refresh tokens as secrets: keep them in a vault and rotate them.
- Prefer **private key JWT / certificate** client authentication, or cloud **workload identity federation**, over
  shared secrets.
- Do not log tokens. They are bearer credentials: whoever holds one can use it.
- Use one client registration per pipeline or application, so access can be revoked and audited individually.
