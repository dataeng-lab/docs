# Security Token Service (STS)

STS issues temporary credentials: an access key ID, a secret access key and a session token. Every role assumption goes through it: EC2 instance roles, Lambda execution roles, cross-account access, SSO and federation. The credentials expire on their own, so there is nothing to rotate or revoke by hand.

![sts](./screenshots/sts.png)

## Main APIs

| API | Used for |
|---|---|
| `AssumeRole` | An IAM principal assumes a role, in the same account or another one |
| `AssumeRoleWithSAML` | A user authenticated by a SAML 2.0 IdP (e.g. AD FS, Entra ID) gets role credentials |
| `AssumeRoleWithWebIdentity` | A user or workload with an OIDC token (Cognito, Google, a GitHub Actions or EKS service account token) gets role credentials |
| `GetSessionToken` | An IAM user gets temporary credentials, usually to satisfy an MFA requirement |
| `GetCallerIdentity` | Returns the account, ARN and user ID of the caller. Handy for checking "who am I" in a script |

## Session duration

- `AssumeRole`: 15 minutes to 12 hours, 1 hour by default. You can't exceed the role's **maximum session duration** setting (1 h by default, raise it up to 12 h).
- **Role chaining** (using role credentials to assume another role): capped at 1 hour.
- `GetSessionToken`: 15 minutes to 36 hours, 12 hours by default.
- Once credentials expire, every call fails. SDKs refresh them automatically when they know how (instance profile, SSO, or an assume-role profile).

## How a role assumption works

1. The role has a **trust policy** saying who may assume it (a principal, an account, a service, or a federated provider).
2. The caller needs `sts:AssumeRole` permission on the role ARN.
3. STS returns credentials. Calls made with them run under the role's permissions policy, optionally narrowed by a session policy.

```bash
aws sts assume-role \
  --role-arn arn:aws:iam::222222222222:role/ReadOnly \
  --role-session-name alice
```

## Gotchas

- Revoking a session early: you can't cancel issued credentials. Instead, attach a policy that denies tokens issued before a given time (the console's "Revoke active sessions" button does this for you).
- Use the **external ID** condition when a third party assumes a role in your account. It prevents the confused deputy problem.
- STS has regional endpoints. Use them (the SDK default today) rather than the legacy global endpoint.
