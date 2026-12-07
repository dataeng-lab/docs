# Identity Access Management (IAM)

## Root account

- Has full access to all services
- The account must be secured (Use MFA to do it)

## Permission

- It's defined using JSON file
- An explicit Deny overrides an Allow everywhere

## User

- Identity to be identified in AWS account
- Two types of access:
  - Programmatic
  - AWS management access
- Once a new user is created => a new URL to log in to the account will be generated

## Group

- Set of users

## Role

- Is an IAM entity that defines a set of permissions for making AWS service request
- Ex: give EC2 full access to S3

## Principal

An entity that can perform actions or access a service (an IAM user, a role session, a federated user, or an AWS service)

## Policy

- To assign permissions to users, groups, or resources we create a policy, which is a document which explicitly lists permissions (the actions)
- **Identity based policy:** attached to an IAM user, group, or role to define their allocated permissions

```json
  {
    "Version": "2012-10-17",
    "Statement": [{
      "Effect": "Allow",
      "Action": ["s3:GetObject"],
      "Resource": ["arn:aws:s3:::my-bucket/*"]
    }]
  }
```

- **Resource based policy:** attached to a resource defining who can access it and perform what actions

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "AllowAccountBRead",
    "Effect": "Allow",
    "Principal": {"AWS": "arn:aws:iam::222222222222:root"},
    "Action": "s3:GetObject",
    "Resource": "arn:aws:s3:::my-bucket/*"
  }]
}
```

### Policy Types

- ***Managed***
  - Created by AWS
  - Read only
  - Useful when we need to assign them to many users
- ***Customer***
  - Created by the user
  - Are readable
  - Useful when we need to assign them to many users
- ***Inline***
  - Attached directly to the user
  - Useful for exception permissions

## Credentials

- Account can be accessed using: User/PWD or Access Key (from cmd)
- STS (Security Token Service): allows to give temporary access between services

### Access Keys

- Allows programmatic access to AWS
- Contains
  - Access Key ID
  - Secret Access Key
- A user can have only ***two*** access keys

### Multi-Factor Authentication

- User to turn it on, administrator cannot enable it
- Administrator can restrict access for example to users that only have MFA

## Monitoring

- Access Analyzer: identify unintended access
- Credential Report: for auditing and compliance

## Best practices

- Create a strong password for your AWS resources
- Use a group email alias with your AWS account
- Enable multi-factor authentication
- Set up AWS IAM users, groups, and roles for daily account access
- Delete your account’s access keys
- Enable CloudTrail in all AWS regions
