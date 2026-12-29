# Amazon MSK

Amazon Managed Streaming for Apache Kafka (MSK) runs Apache Kafka for you: AWS provisions brokers, replaces failed ones, patches them and handles storage. You still design topics, partitions and consumers like on any Kafka cluster. Choose it when you want Kafka's APIs and ecosystem rather than a Kinesis-style service. The site's [Kafka notes](../../../data/05-apache-kafka/01-concepts.md) cover Kafka itself.

## Cluster types

| | MSK Provisioned | MSK Serverless |
|---|---|---|
| Brokers | You choose broker type and count | None to manage |
| Capacity | Scale by adding brokers or changing size | Scales automatically, within per-cluster quotas |
| Configuration | Most Kafka settings can be changed | Limited; IAM authentication only |
| Billing | Broker-hours plus storage | Per cluster-hour, partition-hour and GB in and out |
| Fits | Large or steady workloads, full control | Variable workloads, getting started |

### Provisioned options

- **Standard brokers:** you provision EBS storage per broker; storage auto-scaling can grow it. **Tiered storage** moves older segments to cheaper storage so you can keep long retention without large disks.
- **Express brokers:** higher throughput per broker, faster scaling and recovery, and storage you don't size or manage.
- Brokers spread across 2 or 3 AZs; use replication factor 3 with `min.insync.replicas=2` for production topics.

### KRaft and ZooKeeper

New clusters use KRaft mode, where Kafka manages its own metadata. Older clusters may still run with ZooKeeper; AWS manages either one, and you never run ZooKeeper nodes yourself.

## MSK Connect

Managed Kafka Connect workers. Upload a connector plugin (Debezium for CDC, the S3 sink, JDBC, etc.) and MSK Connect runs and scales the workers. See [Kafka Connect](../../../data/05-apache-kafka/06-kafka-connect.md).

## Security

- **Authentication:** IAM access control (no Kafka ACLs to manage; permissions are IAM policies), SASL/SCRAM with credentials in Secrets Manager, or mutual TLS. Unauthenticated access is possible but not for production.
- **Encryption:** at rest by default with KMS; in transit with TLS between clients and brokers and between brokers.
- **Network:** brokers live in your VPC subnets. Multi-VPC private connectivity and public access are optional.

## Monitoring

- CloudWatch metrics at several levels of detail (cluster, broker, topic, partition), including consumer lag.
- Open monitoring with Prometheus (JMX and node exporters).
- Broker logs to CloudWatch Logs, S3 or Firehose. API calls are logged in CloudTrail.

## Integrations

- Lambda can consume MSK topics (event source mapping).
- Firehose can read an MSK topic and deliver to S3 or other destinations.
- Glue streaming jobs, Managed Service for Apache Flink, and Spark on EMR all read Kafka.
- AWS Glue Schema Registry works with Kafka clients for Avro, JSON Schema and Protobuf.

## MSK vs Kinesis Data Streams

| | MSK | Kinesis Data Streams |
|---|---|---|
| API | Kafka (open source, portable) | AWS-specific |
| Unit of scale | Partitions on brokers | Shards |
| Ordering | Per partition | Per shard |
| Retention | Configurable, unlimited with tiered storage | 24 hours to 365 days |
| Message size | 1 MB default, configurable higher | 1 MB |
| Ecosystem | Kafka Connect, Kafka Streams, ksqlDB, any Kafka client | AWS SDK, KCL, native AWS integrations |
| Operations | More to tune (partitions, configs, broker sizing) | Very little, especially in on-demand mode |

Pick MSK if you already use Kafka, need its ecosystem, or want to avoid AWS lock-in. Pick Kinesis for a simpler, AWS-native stream with less to operate.
