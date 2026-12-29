# Identity Federation

Federation lets people who are already managed in another identity system (corporate directory, Google, a social login) use AWS without an IAM user. The external identity provider (IdP) authenticates them, and AWS trusts the IdP's assertion and hands out temporary role credentials through [STS](./01-sts.md).

![identityFederation](./screenshots/identityFederation.png)

## Options

| Option | For | How it works |
|---|---|---|
| **IAM Identity Center** | Employees across many accounts | Connects to your IdP (Entra ID, Okta, Google Workspace, AD, or its built-in directory). Users get a portal and the CLI uses `aws sso login`. Access is defined as permission sets per account. The recommended default. |
| **SAML 2.0 federation in IAM** | Employees, single account or legacy setups | You create a SAML identity provider in IAM and roles that trust it. The IdP posts a SAML assertion and STS calls `AssumeRoleWithSAML`. |
| **OIDC / web identity federation** | Workloads and apps | An OIDC token is exchanged through `AssumeRoleWithWebIdentity`. Common for GitHub Actions, EKS service accounts (IRSA), and mobile apps. |
| **Amazon Cognito** | End users of your own app | User pools handle sign-in (including social and SAML logins). Identity pools trade the token for AWS credentials. See [Cognito](./03-cognito.md). |
| **Custom identity broker** | Legacy | Your own service authenticates users and calls STS. Only use it when the IdP supports neither SAML nor OIDC. |

## Why bother

- Users are created and removed in one place. When someone leaves the company, they lose AWS access as well.
- No long-lived AWS passwords or access keys.
- CloudTrail still records who did what, because the session name carries the user identity.

## Tips

- Map IdP groups to roles or permission sets. Don't map individual users.
- Keep session durations short for privileged roles.
- For CI/CD, prefer OIDC federation over storing access keys in the CI system.
