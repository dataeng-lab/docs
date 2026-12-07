# CloudTrail

- Governance, compliance and audit for your AWS account
- Enabled by default
- History of events / API calls made in your account from:
  - Console
  - SDK
  - CLI
  - AWS Services
- Can send logs to CloudWatch Logs
- Resource deleted? Check CloudTrail first
- Keeps only the past **90 days of activity**
- Shows only **Create, Modify or Delete** events by default
- Can:
  - List all the events you choose in detail
  - Store them in S3 for further analysis
  - Be region specific or global
- Logs stored in S3 get **SSE-S3 encryption**
- Control access to the S3 logs with IAM, bucket policies, etc.
- Near real-time intrusion detection

## Best practices

- Configure CloudTrail in all AWS accounts and Regions
- Use separate trails for different use cases
- Enable MFA-delete and versioning on the S3 bucket holding the logs
- Enable log file integrity validation
- Encrypt log files at rest
- Use advanced event selectors with data events
- Integrate with Amazon CloudWatch Logs
- Use CloudTrail Insights to spot anomalous API activity
- Use AWS Config rules to meet CloudTrail standards for the CIS AWS Foundations Benchmark controls

See [https://aws.amazon.com/fr/blogs/mt/aws-cloudtrail-best-practices/](https://aws.amazon.com/fr/blogs/mt/aws-cloudtrail-best-practices/)
