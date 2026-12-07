# Cognito

- Decentralized, managed authentication
  - Sign-in and sign-up for your app
  - Social identity providers: Facebook, ...

## Components

- **User pools**
  - Decentralized user repository
  - Handles:
    - Sign-in
    - Sign-up
    - Account recovery
    - Account confirmation

- **Identity pools**
  - Give ***temporary AWS credentials*** to access services, e.g. S3, DynamoDB, ...
  - Generated using the SDK

## Cognito Workflow

1. Authenticate and get tokens
2. Exchange tokens for AWS credentials
3. Call AWS services with those credentials

![cognito](../Other/Cognito/archi.PNG)

- **Web Identity Provider**: exchanges identity and security info between the ***IdP*** and the app
- **Identity Provider:** Facebook, GitHub,...
- **Types**
  - SAML (Single Sign On, SSO)
  - OpenID
  - OAuth

  ![identity_pool](../Other/Cognito/identy_pool.PNG)

- **Cognito Sync**
  - Syncs ***user data*** and ***preferences*** across devices with one line of code
  - Uses:
    - **Push synchronization** to push updates and sync data
    - Simple Notification Service (SNS) to notify all user devices when cloud data changes

    ![sync](../Other/Cognito/sync.PNG)

## Conclusion

![resume](../Other/Cognito/resume.png)
