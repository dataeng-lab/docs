# AWS Health

AWS Health tells you about AWS-side events that affect your resources: service outages, scheduled maintenance (an EC2 host retirement, an RDS patch), and account notices like expiring certificates.

## AWS Health Dashboard

One dashboard with two views:

- **Service health**: the public status of every AWS service by Region. Doesn't need sign-in.
- **Your account health**: events that affect resources in your account, with the affected resources listed and remediation guidance. This used to be called the Personal Health Dashboard.

It shows open issues, scheduled changes and other notifications, including events planned for the future.

## Automating responses

- Health events are sent to **EventBridge**, so you can react automatically: notify a Slack channel through SNS, restart an instance scheduled for retirement, open a ticket.
- The **AWS Health API** lets you query events programmatically. It needs a Business, Enterprise On-Ramp or Enterprise support plan.
- **Organizational view**: with AWS Organizations, see events for all accounts from the management account or a delegated administrator.
