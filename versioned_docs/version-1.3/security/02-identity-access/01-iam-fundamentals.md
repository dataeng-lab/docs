---
title: IAM Fundamentals
---

# Identity and Access Management (IAM)

IAM answers three questions, often called **AAA**:

| | Question | Examples |
|---|---|---|
| **Authentication** | Who are you? | Password + MFA, Kerberos ticket, OAuth2 token, X.509 certificate, cloud workload identity |
| **Authorization** | What are you allowed to do? | `GRANT SELECT ON sales.orders`, IAM policy on an S3 prefix, Kafka ACL |
| **Accounting / Audit** | What did you do? | CloudTrail, warehouse query history, Ranger audit logs |

## Authentication

### Factors

- **Something you know**: password, PIN.
- **Something you have**: phone authenticator app, hardware key (FIDO2/YubiKey), smart card.
- **Something you are**: fingerprint, face.

**MFA (multi-factor authentication)** combines at least two *different* factors, for example a password plus a
hardware key. Two passwords are not MFA. Require MFA for every human with access to production data, consoles,
or warehouses.

### Human identities vs. machine identities

Data platforms usually have far more **machine identities** (pipelines, jobs, connectors) than people.

| | Humans | Machines (workloads) |
|---|---|---|
| Authenticate with | SSO (SAML/OIDC) + MFA | Workload identity, short-lived tokens, Kerberos keytabs, mTLS certificates |
| Avoid | Shared accounts, local DB users | Long-lived static keys, a person's credentials reused by a job |
| Examples | Analyst in Snowflake through Okta | Airflow task assuming an AWS IAM role, Spark on Kubernetes using a service account |

Prefer **federated, short-lived credentials** for workloads: AWS IAM roles (instance profiles, IRSA/EKS Pod
Identity), GCP Workload Identity, Azure Managed Identities. They expire on their own and cannot be committed to
Git by mistake.

## Authorization models

- **DAC (discretionary)**: the owner of an object grants access to others, like classic file permissions.
- **RBAC (role-based)**: permissions are attached to roles and users get roles. Example: `analyst_finance` can
  read `finance.*`. Simple and auditable, but the number of roles can explode.
- **ABAC (attribute-based)**: decisions use attributes of the user, the data, and the context. Example: "allow
  if `user.department == data.owner_department` and `data.classification != 'restricted'`". Combined with tags on
  columns, this is how most modern catalogs (Unity Catalog, Lake Formation, Ranger, Snowflake tags) scale.
- **ReBAC (relationship-based)**: access derives from relationships (owner of, member of). Common in
  application authorization.

A practical pattern for a data platform:

```
Groups (from the IdP, e.g. Entra ID / Okta)
   └── mapped to warehouse/lake roles (RBAC)
          └── refined by tag-based policies on sensitive columns (ABAC)
```

Manage users and groups in the identity provider. Never create local accounts in each tool.

## Privileged access

Admin roles such as warehouse `ACCOUNTADMIN`, cluster root, `dba`, or KMS key admin need extra controls:

- **PAM (Privileged Access Management)**: vaulted credentials, session recording, check-out/check-in.
- **Just-in-time elevation**: request admin rights for a time window, with approval.
- **Break-glass accounts**: emergency accounts with strong credentials stored offline. Every use raises an alert.

## Audit and detection

- Log every authentication and authorization decision, and every data access on sensitive objects.
- Detect abnormal behaviour: a login from a new country, a sudden bulk export, a service account used
  interactively, a password change followed by mass reads. **UEBA (User and Entity Behavior Analytics)** tools
  automate this.
- Run periodic **access reviews**: owners confirm that each grant is still needed.

See [Audit & Monitoring](../07-governance-audit/01-audit-monitoring.md).
