# CloudWatch

- Monitoring and observability platform
- Metrics
  - Default
  - Custom

## System metrics

- Come out of the box. The more managed the service, the more you get.

## Application metrics

- Install the **CloudWatch agent** to get data from inside your EC2 instances

## Alarms

## CloudWatch Logs

- **Log Group:** collection of log streams
- **Log Stream:** collection of log events from the same source
- **Log Event:** record of what happened: a timestamp plus the data
- Logs can be streamed to
  - S3
  - Kinesis Data Streams
  - Kinesis Firehose
  - AWS Lambda
- Encrypted by default; you can use your own keys
