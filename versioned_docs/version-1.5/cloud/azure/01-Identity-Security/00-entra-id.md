# Microsoft Entra ID

Microsoft Entra ID is Microsoft's cloud identity provider. It signs in users and applications for Azure, Microsoft 365 and thousands of SaaS apps, and it issues the tokens every Azure API call is checked against. If you work in Azure, every person, app and automation you deal with is an identity in an Entra tenant.

:::note
Azure Active Directory was renamed **Microsoft Entra ID** in 2023. Features, APIs and licenses didn't change. You'll still see "Azure AD" in older docs, PowerShell modules and screenshots.
:::

## Entra ID is not Active Directory

| | Active Directory Domain Services (on-prem) | Microsoft Entra ID |
|---|---|---|
| Protocols | Kerberos, NTLM, LDAP | OAuth 2.0, OpenID Connect, SAML |
| Structure | Domains, forests, OUs, Group Policy | Flat tenant, no OUs or GPOs |
| Devices | Domain-joined machines | Entra-joined or registered devices, managed with Intune |
| Use | Windows networks and file servers | Cloud and web apps, Azure |

If you need Kerberos, LDAP or domain join for legacy apps in Azure, use **Microsoft Entra Domain Services** (managed domain controllers synced from Entra ID) or run your own domain controllers on VMs.

## Tenants

- A tenant is a dedicated instance of Entra ID for one organization, identified by a tenant ID and a domain such as `contoso.onmicrosoft.com`. You can add custom domains.
- Every Azure subscription trusts exactly one tenant. One tenant can hold many subscriptions.

## Identities

- **Users:** members of the tenant, or **guests** invited from other organizations (B2B collaboration).
- **Groups:**
  - Security groups, used for access to apps and Azure resources.
  - Microsoft 365 groups, which come with a shared mailbox, calendar and SharePoint site.
  - Membership is assigned or **dynamic** (rule-based, e.g. `department -eq "Finance"`). Dynamic groups need a P1 license.
- **Applications:**
  - An **app registration** is the definition of an app: its client ID, redirect URIs, credentials (secret or certificate) and the API permissions it asks for. It lives in the tenant where the app was created.
  - A **service principal** (shown as an **enterprise application**) is the app's identity in a specific tenant. It is what you assign roles to. A multi-tenant app has one registration and a service principal in each tenant that uses it.
- **Managed identities:** service principals that Azure creates and rotates for you, so code running in Azure can get tokens without storing any secret.

| | System-assigned | User-assigned |
|---|---|---|
| Created | Enabled on one resource | As a standalone resource |
| Lifecycle | Deleted with the resource | Independent |
| Sharing | One resource only | Can be attached to many resources |
| Good for | A single app that needs its own identity | Several resources that need the same access, or identities created before the resource |

Prefer managed identities over app registrations with secrets whenever the code runs in Azure. Outside Azure (GitHub Actions, another cloud), use **workload identity federation** so the external system exchanges its own token for an Entra token instead of storing a secret.

## How a token flow works

![Token flow: the client signs in to Microsoft Entra ID (shown under its old name Azure AD), gets a token, calls the server with it, and the server validates the token before answering](../screenshots/azure-ad.PNG)

1. The client signs in to Entra ID (password, MFA, certificate or managed identity).
2. Entra ID returns tokens: an **ID token** (who the user is, OpenID Connect) and an **access token** for a specific API (OAuth 2.0), both JWTs.
3. The client calls the API with the access token in the `Authorization: Bearer` header.
4. The API validates the token's signature, issuer, audience and expiry against Entra ID's published keys, then checks the scopes or roles it contains.
5. The API returns the result. When the access token expires (typically after about an hour), the client uses a refresh token to get a new one.

Azure Resource Manager works the same way: `az login` gets you a token for `https://management.azure.com`, and every CLI command sends it.

## Authentication

- **MFA:** a second factor (Authenticator app, FIDO2 key, phone). Turn it on for everyone; Azure now enforces MFA for portal, CLI and PowerShell sign-ins.
- **Security defaults:** free baseline that requires MFA and blocks legacy authentication. Use it if you don't have P1.
- **Conditional Access (P1):** if/then policies on each sign-in, e.g. "require MFA from outside the corporate network", "block legacy protocols", "only compliant devices can open the Azure portal". This replaces security defaults once you need exceptions.
- **Passwordless:** Windows Hello for Business, FIDO2 keys, passkeys in Authenticator.
- **Self-service password reset (SSPR):** users reset their own password after verifying with registered methods.
- **Identity Protection (P2):** risk-based policies on risky sign-ins and leaked credentials.

## Hybrid identity

To use on-prem AD accounts in the cloud, sync them to Entra ID with **Entra Connect Sync** (server you install) or **Entra Cloud Sync** (lightweight agents, managed from the cloud). Then choose how users authenticate:

| Method | How it works | Notes |
|---|---|---|
| Password hash sync | A hash of the password hash is synced; Entra ID checks the password | Simplest and recommended; works if on-prem is down |
| Pass-through authentication | Agents on-prem validate the password against AD | Passwords never leave on-prem; depends on the agents |
| Federation (AD FS) | Entra ID redirects sign-in to your federation server | Most complex; only for requirements the other two can't meet |

## External identities

- **B2B collaboration:** invite partners as guests; they sign in with their own organization's account.
- **Entra External ID:** customer identity (sign-up and sign-in for your public apps). It replaces Azure AD B2C, which no longer accepts new customers.

## Roles and licenses

- **Entra roles** control the directory itself: Global Administrator, User Administrator, Application Administrator, etc. Keep Global Administrators few (two to four, with break-glass accounts).
- **Azure RBAC roles** control Azure resources (Owner, Contributor, Reader). They're separate systems. A Global Administrator has no access to subscriptions by default but can elevate to User Access Administrator at the root. See [Azure RBAC](./01-rbac.md).
- **Privileged Identity Management (PIM, P2):** make admin roles eligible instead of permanent, so people activate them for a few hours with justification and approval.
- **Licenses:** Free (users, groups, SSO, basic MFA via security defaults), **P1** (Conditional Access, dynamic groups, hybrid features), **P2** (P1 plus Identity Protection and PIM). Governance features (access reviews, entitlement management) come with P2 or the Entra ID Governance add-on.

## Gotchas

- Client secrets on app registrations expire (24 months maximum in the portal). Track expiry or use certificates, managed identities or federation.
- Guest users can enumerate parts of the directory by default; restrict guest permissions in external collaboration settings.
- Deleting a user-assigned managed identity breaks every resource using it, and recreating one with the same name gives a new principal ID, so role assignments must be redone.
