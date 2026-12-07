# Amazon OpenSearch (ELK)

- Search engine and analysis tool
- Visualization (Kibana)
- Data pipeline (Beats / Logstash)
- Scales horizontally

## ELK in AWS

- Fully managed, but not serverless
- Scale up or down without downtime **(but not automatically)**
- Pay for use: instance-hours, storage, data transfer
- Network isolation
- AWS integration
  - S3 buckets (via Lambda to Kinesis)
  - Kinesis Data Streams
  - DynamoDB Streams
  - CloudWatch / CloudTrail
  - Zone awareness

- **Cognito ??**
