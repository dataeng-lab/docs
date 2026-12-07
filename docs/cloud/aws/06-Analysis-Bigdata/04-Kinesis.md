# Kinesis

- **Kinesis Streams**
  - Real-time ingestion
  - You build the consumers and scale the stream
- **Data Firehose**
  - Delivers data to S3, Redshift, ELK or Splunk
  - Near real-time (60 seconds)
  - Plug and play with AWS services

- Real-time analysis on streams with SQL

![Kinesis](screenshots/kinesis.PNG)

- **Common use-cases**
  - Streaming ETL
  - Continuous metric generation
  - Responsive analytics

## Cost

- Pay only for what you use (not cheap)
- Serverless; scales automatically
- IAM permissions grant access to the streaming source and destination(s)
- Schema discovery
- **RANDOM_CUT_FOREST**
  - SQL function for anomaly detection on numeric columns in a stream
  - Novel way to spot outliers so you can handle them as needed
  - Example: anomalous subway ridership during the NYC marathon
