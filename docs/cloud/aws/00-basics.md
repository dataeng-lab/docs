# Basics

- [Access Management basics](#access-management-basics)
- [Security Responsibility Models](#security-responsibility-models)
- [Service Models](#service-models)
- [High Availability (HA) and Fault Tolerance (FT)](#high-availability-ha-and-fault-tolerance-ft)
- [RPO and RTO](#rpo-and-rto)
- [Scaling](#scaling)
- [Tiered Application](#tiered-application)
- [Encryption](#encryption)
- [AWS account](#aws-account)

## Access Management basics

1. **Principal:** identity that makes a request
2. **Authentication:** verifying who the principal is
3. **Identity:** object that authenticates and is authorized to access resources
4. **Authorization:** allowing or denying an identity access to resources

## Security Responsibility Models

- Security ***IN*** the cloud: customer's job
- Security ***OF*** the cloud: AWS's job

## Service Models

- **IaaS (Infrastructure as a Service):** you manage the infrastructure (ex: EC2)
- **PaaS (Platform as a Service):** you manage data and application (ex: EMR)
- **SaaS (Software as a Service):** you manage only the data (Ex: ??)

## High Availability (HA) and Fault Tolerance (FT)

- **HA:** recover fast after a failure, keeping downtime low
- **FT:** keep running through the failure with no user impact. Harder and more expensive

## RPO and RTO

- **Recovery Point Objective**
  - How much data loss the business can tolerate, in time
  - Max time between the failure and the last good backup
- **Recovery Time Objective**
  - Max time a system can be down
  - How long recovery takes

## Scaling

- **Vertical:** bigger server (more CPU and RAM)
- **Horizontal:** more servers

## Tiered Application

- Monolithic
- Microservices

## Encryption

- Encryption in flight (SSL)
  - Data encrypted before sending, decrypted by the receiving server
  - Protects against MITM (man-in-the-middle) attacks
  - SSL certificates secure HTTPS
- Server side encryption at rest
- Client side encryption
  - Client encrypts the data; the server **never** decrypts it

## AWS account

- Has:
  - Account ID
  - Sign-in URL (customizable with an account alias)
