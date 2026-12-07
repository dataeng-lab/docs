---
title: Single Sign-On (SSO)
---

# Single Sign-On (SSO)

With SSO, users authenticate **once**, with a central **Identity Provider (IdP)**, and get access to many
applications (**Service Providers, SP**) without logging in again. For a data platform, this means one corporate
identity for the warehouse, BI tool, notebooks, orchestrator, and catalog, with MFA enforced in one place.

Benefits:

- **One place to enforce MFA** and conditional access (device posture, location).
- **Immediate offboarding**: disabling the user in the IdP cuts access to every connected tool.
- **No local passwords** spread across tools.
- **Group-based access**: IdP groups flow into tools, often with SCIM provisioning.

## Protocols

| Protocol | Format | Typical use |
|---|---|---|
| **SAML 2.0** | XML assertions, signed by the IdP | Enterprise web apps (Snowflake, Tableau, Databricks, AWS console) |
| **OpenID Connect** | JWT ID tokens over OAuth 2.0 | Modern web apps, mobile, APIs, Airflow, Superset, Grafana |
| **Kerberos** | Tickets | On-premise and Windows domains, Hadoop |

### SAML flow (SP-initiated)

1. The user opens the application (SP), for example the BI tool.
2. The SP redirects the browser to the **IdP** with a SAML `AuthnRequest`.
3. The user authenticates at the IdP (password + MFA), unless they already have a session.
4. The IdP posts a **signed SAML assertion** back to the SP. It contains the user's identity (`NameID`) and
   attributes such as email and groups.
5. The SP validates the signature with the IdP's certificate and opens a session.

Main components: **User**, **Identity Provider** (Okta, Entra ID, Ping, Keycloak, ADFS), and **Service Provider**
(the application).

### OpenID Connect

OIDC uses the OAuth 2.0 Authorization Code flow and returns an **ID token** (a JWT) describing the user. It is
simpler to integrate than SAML and also works for APIs and mobile apps. See
[OAuth 2.0 & OpenID Connect](./04-oauth2-oidc.md).

## SCIM provisioning

SSO handles *login*. **SCIM (System for Cross-domain Identity Management)** handles *lifecycle*: it automatically
creates, updates, and deactivates users and groups in the target tool when they change in the IdP. Enable SCIM
for warehouses and BI tools so that group-based roles stay in sync and leavers are removed automatically.

## Good practices

- Enforce SSO and disable password login for humans in every tool that supports it. Keep one break-glass
  admin account.
- Map IdP groups to roles in each tool. Do not grant permissions to individual users.
- Use SSO for humans only. Pipelines and service accounts use key pairs, OAuth client credentials, or workload
  identity.
- Monitor IdP logs for impossible travel, MFA fatigue (repeated push prompts), and new device registrations.
