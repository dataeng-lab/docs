# Identity Federation

- Lets users outside of AWS assume a temporary role for accessing AWS resources
- These users assume identity provided access role
- Federation assumes a form of 3rd party authentication, could be:
  - LDAP
  - Microsoft Active Directory (~= SAML)
  - Single Sign On
  - OpenID
  - Cognito

- Using federation, you don't need to create IAM users (user management is outside of AWS)

- **QST** May ask for given identity federation
- **SAML Federation**
- **Custom Identity Broker Application**
- **AWS Cognito - Federation Identity Pools**

![identityFederation](./screenshots/identityFederation.png)
