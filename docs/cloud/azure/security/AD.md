# Azure Active Directory

- **Identity:** a thing that gets authenticated
  - User with username and password
  - Application or service using secret key or certificates

- **Azure AD:** is an identity provider
  - Centralized user management
  - Enables high security
  - Additional features like MFA, Access Control List (ACL), ...

- **Managed identities**
  - **System-assigned**
    - Its lifecycle depends on Azure resource lifecycle (automatic management)
    - Cannot be shared with multiple resources
  - **User-assigned**
    - Its lifecycle is independent of any Azure resource lifecycle
    - Can be shared with other resources

![Azure AD](../screenshots/azure-ad.PNG)
