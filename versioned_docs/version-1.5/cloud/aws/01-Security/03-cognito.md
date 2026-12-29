# Cognito

Cognito adds sign-up, sign-in and access control to web and mobile apps. Use it when the users are your customers, not your employees (for employees, see [IAM Identity Center](./02-identityFederation.md)).

It has two separate parts that are often used together.

![cognito](../Other/Cognito/archi.PNG)

## User pools: who is the user?

A managed user directory and OpenID Connect provider.

- Sign-up, sign-in, email/phone verification, password reset, MFA, and passkeys.
- Federation: users can sign in with Google, Facebook, Apple, Amazon, or any SAML or OIDC provider. Cognito turns them all into user pool users.
- **Managed login** (formerly the hosted UI): a ready-made sign-in page with OAuth 2.0 endpoints, so you don't build the screens yourself.
- After sign-in, the app gets three JWTs:
  - **ID token**: who the user is (claims such as email and groups).
  - **Access token**: what they can call. Validate it in your API.
  - **Refresh token**: gets new ID and access tokens without signing in again.
- **Lambda triggers** customize the flow: pre-sign-up validation, custom claims in the token, migrating users from an old system.
- API Gateway and ALB can validate user pool tokens directly.

## Identity pools: which AWS credentials?

Identity pools (federated identities) exchange a token for **temporary AWS credentials**, so the app can call AWS services such as S3 or DynamoDB directly.

- They accept tokens from user pools, social providers, SAML and OIDC. They can also give guest (unauthenticated) access.
- Each user gets an IAM role. You can choose it by rule or token claim, and policy variables such as `${cognito-identity.amazonaws.com:sub}` restrict each user to their own data (e.g. their own S3 prefix).

![identity_pool](../Other/Cognito/identy_pool.PNG)

## Typical flow

1. The user signs in to the user pool and the app receives JWTs.
2. Either the app calls your API with the access token (API Gateway checks it),
3. or the app trades the ID token at the identity pool for AWS credentials and calls AWS services directly.

## Which one do I need?

| Need | Use |
|---|---|
| Login for my app, then calls to my own API | User pool only |
| App calls S3/DynamoDB directly from the client | User pool + identity pool |
| Guest access to a few AWS resources | Identity pool with unauthenticated role |

:::note
**Cognito Sync** (syncing user data between devices) is a legacy feature. AWS recommends AWS AppSync for new apps.
:::
