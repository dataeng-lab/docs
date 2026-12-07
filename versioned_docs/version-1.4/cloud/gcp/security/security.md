# Basics

## IAM

Apply policies that define **who** can do **what** on **which** resources.

The **who** part of an IAM policy can be:

- Google account
- Google group
- Service account
- Cloud Identity domain

The **can do what** part of an IAM policy is defined by a **role**.

### Roles

A role is a collection of permissions.

- Primitive roles
  - Owner
  - Editor
  - Viewer
  - Billing Admin
- Predefined roles (managed by Google)
- Custom roles
  - Can only be applied to either the project level or organization level. They can’t be applied to the folder level.

### Cloud Identity

- IDaaS (Identity as a Service)
- Originally from G Suite
- Allows Single Sign-On (SSO)
- Available identities:
  - Google account (managed account) or unmanaged account
  - Service account
    - Used when you want to authenticate machines like VMs to use other GCP services
  - Google Group, G Suite Domain, Cloud Identity Domain

### Resources

- Project or Folders
- Cloud services (Pub/Sub, BigQuery, ...)
- Aspect of service (Topics, Datasets, Tables, ...)

## Cloud KMS

## Cloud IAP
