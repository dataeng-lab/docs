# Cognito

- Decentralized managed way for authentication
  - Sign-in, sign-up for your app
  - Social identity providers: Facebook, ...

## Components

- **User pools**
  - Decentralized repository of users
  - Handles the actions
    - Sign-in
    - Sign-up
    - Account recovery
    - Account confirmation

- **Identity pools**
  - Provides ***temporary AWS credentials*** to access services, e.g. S3, DynamoDB, ...
  - It is generated using SDK

## Cognito Workflow

1. Authenticate and get tokens
2. Exchange tokens and get AWS credentials
3. Access AWS service using credentials

![cognito](../Other/Cognito/archi.PNG)

- **Web Identity Provider**: exchange identity and security information between ***IdP*** and Application
- **Identity Provider:** Facebook, GitHub,...
- **Types**
  - SAML is of type Single Sign On (SSO)
  - OpenID
  - OAuth

  ![identity_pool](../Other/Cognito/identy_pool.PNG)

- **Cognito Sync**
  - Sync ***user data*** and ***preferences*** across devices with one line of code
  - Uses:
    - **Push synchronization** to push updates and synchronize data
    - Simple Notification Service (SNS) to send notifications to all user devices when data in cloud changes

    ![sync](../Other/Cognito/sync.PNG)

## Conclusion

![resume](../Other/Cognito/resume.png)
