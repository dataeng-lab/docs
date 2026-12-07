# Identity Federation

- Lets users outside AWS assume a temporary role to access AWS resources
- These users assume an access role provided by the identity provider
- Relies on 3rd party authentication, e.g.:
  - LDAP
  - Microsoft Active Directory (~= SAML)
  - Single Sign On
  - OpenID
  - Cognito
- No IAM users needed: user management stays outside AWS

- **QST** May ask for given identity federation
- **SAML Federation**
- **Custom Identity Broker Application**
- **AWS Cognito - Federation Identity Pools**

![identityFederation](./screenshots/identityFederation.png)
