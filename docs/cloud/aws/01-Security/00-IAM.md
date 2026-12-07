# Identity Access Management (IAM)

## Root account

- Full access to all services
- Secure it with MFA

## Permission

- Defined in JSON
- An explicit Deny always overrides an Allow

## User

- Identity in an AWS account
- Two access types:
  - Programmatic
  - AWS management access
- Creating a new user generates a new login URL for the account

## Group

- Set of users

## Role

- IAM entity with a set of permissions for making AWS service requests
- Ex: give EC2 full access to S3

## Principal

Entity that can act on or access a service: an IAM user, a role session, a federated user, or an AWS service.

## Policy

- Document that lists permissions (actions); used to grant them to users, groups or resources
- **Identity based policy:** attached to an IAM user, group or role; defines what it can do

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

- **Resource based policy:** attached to a resource; defines who can access it and what they can do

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
  - Good for assigning to many users
- ***Customer***
  - Created by you
  - Readable
  - Good for assigning to many users
- ***Inline***
  - Attached directly to the user
  - Good for one-off exceptions

## Credentials

- Access the account with user/password or an access key (from the command line)
- STS (Security Token Service): temporary access between services

### Access Keys

- Programmatic access to AWS
- Made of:
  - Access Key ID
  - Secret Access Key
- Max ***two*** access keys per user

### Multi-Factor Authentication

- Users turn it on themselves; an administrator can't enable it for them
- An administrator can restrict access, e.g. to MFA users only

## Monitoring

- Access Analyzer: finds unintended access
- Credential Report: auditing and compliance

## Best practices

- Use a strong password for your AWS resources
- Use a group email alias for your AWS account
- Enable MFA
- Use IAM users, groups and roles for daily access
- Delete your account's access keys
- Enable CloudTrail in all AWS regions
