# Basics

The ideas that the rest of the AWS notes rely on: where AWS runs, who is responsible for what, how resilience is measured, and how an account and its bill work.

## Global infrastructure

- **Region**: a geographic area (e.g. `eu-west-3`, Paris) with its own independent set of data centers. Most services are regional, and data stays in a Region unless you move it.
- **Availability Zone (AZ)**: one or more data centers inside a Region, with separate power and networking. Regions have at least three AZs, linked by low-latency private fiber. Spreading across AZs is the standard way to survive a data center failure.
- **Edge location**: a point of presence used by CloudFront, Route 53, Global Accelerator and Shield to sit close to users. There are many more edge locations than Regions.
- **Local Zone**: an extension of a Region placed in a large city, for single-digit-millisecond latency to local users.
- **Wavelength Zone**: AWS compute and storage placed inside a telecom 5G network, for mobile edge apps.
- A few services are **global** rather than regional: IAM, Route 53, CloudFront, Organizations.

How to pick a Region: data residency and compliance first, then latency to users, then service availability (not every service is in every Region), then price (it varies by Region).

## Shared responsibility model

- **AWS** is responsible for security **of** the cloud: data centers, hardware, network, and the virtualization layer.
- **You** are responsible for security **in** the cloud: your data, IAM, network rules, encryption choices, and whatever software you manage.

The line moves with the service:

| Service | AWS manages | You manage |
|---|---|---|
| EC2 | Hardware, hypervisor | Guest OS patches, runtime, app, security groups, data |
| RDS | Hardware, OS, database engine patching, backups | Database users, network access, encryption settings, data |
| Lambda | Everything up to the runtime | Function code, IAM role, data |
| S3 | Storage infrastructure | Bucket policies, public access settings, encryption choice, data |

## Service models

| Model | You manage | AWS example |
|---|---|---|
| IaaS | OS, runtime, app, data | EC2, EBS, VPC |
| PaaS | App and data | Elastic Beanstalk, RDS, EMR |
| SaaS | Only your data and users | Amazon QuickSight, Amazon WorkSpaces |
| Serverless / FaaS | Code and configuration | Lambda, Fargate, DynamoDB |

## High availability, fault tolerance, disaster recovery

- **High availability (HA)**: the system recovers quickly from a failure, with some downtime tolerated. Example: RDS Multi-AZ fails over to a standby in a minute or two.
- **Fault tolerance (FT)**: the system keeps working through a failure with no visible impact. It costs more because the spare capacity is always running.
- **Disaster recovery (DR)**: bringing the system back after a large event, such as a whole Region going down.

## RPO and RTO

- **RPO (Recovery Point Objective)**: how much data you can afford to lose, measured in time. An RPO of 1 hour means backups or replication must run at least every hour.
- **RTO (Recovery Time Objective)**: how long the system can be down before it must be back.

Lower RPO and RTO cost more. The four classic DR strategies, from cheapest and slowest to most expensive and fastest:

| Strategy | What runs in the DR Region | Typical RTO / RPO |
|---|---|---|
| Backup and restore | Nothing; only backups and snapshots copied there | Hours |
| Pilot light | Core data replicated (e.g. a database replica); app servers off | Tens of minutes |
| Warm standby | A scaled-down but working copy of the whole stack | Minutes |
| Multi-site active/active | Full production in two or more Regions | Near zero |

## Scaling

- **Vertical (scale up)**: a bigger instance. Simple, but limited by the largest size, and usually needs a restart.
- **Horizontal (scale out)**: more instances behind a load balancer. This is how most AWS designs scale. The app should be stateless, with session data kept in ElastiCache or DynamoDB rather than on the server.
- **Elasticity**: scaling out and back in automatically with load (Auto Scaling), so you don't pay for idle capacity.

## AWS account

- An account is a container for resources and the boundary for billing and security. It has a 12-digit **account ID** and a console sign-in URL. You can replace the ID in the URL with an **account alias**.
- The **root user** is the email address used to create the account. It has unrestricted access. Protect it with MFA, create no access keys for it, and use it only for the few tasks that require it, such as closing the account or changing the support plan.
- For day-to-day work, use IAM Identity Center or IAM roles (see [IAM](./01-Security/00-IAM.md)).
- Companies usually run many accounts (prod, dev, security, logging) grouped under [AWS Organizations](./08-ManagementGoverance/03-Organizations.md).

## Pricing basics

- **Pay as you go**: you pay for compute time, storage used, requests and data transfer. Commitments (Savings Plans, Reserved Instances) lower the rate.
- **Data transfer**: traffic into AWS is free. Traffic out to the internet is charged, as is traffic between Regions. Traffic between AZs is usually charged too. Data transfer often explains a surprising bill.
- **Free Tier**: a limited allowance for new accounts plus some always-free quotas (for example Lambda requests). Check the current terms before relying on it.
- **AWS Budgets**: alerts when actual or forecast spend crosses a threshold. Set one up on day one.
- **Cost Explorer**: shows past spend by service, account or tag, and forecasts the rest of the month.
- **Cost allocation tags**: tag resources (e.g. `project`, `env`) so you can split the bill.

For encryption concepts, see [Encryption](./01-Security/05-encryption.md).
