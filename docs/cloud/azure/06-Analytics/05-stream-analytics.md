# Azure Stream Analytics

Azure Stream Analytics (ASA) is a serverless stream processing service. A job reads events from inputs, runs a SQL-like query continuously, and writes results to outputs. Use it for real-time aggregation, filtering, alerting and simple anomaly detection on IoT, logs or clickstreams, when SQL is enough.

## How a job works

- **Inputs:**
  - Streaming: [Event Hubs](./06-event-hubs.md), IoT Hub, Blob Storage / ADLS Gen2 (new files).
  - Reference data (slowly changing lookup data): Blob Storage / ADLS Gen2, Azure SQL Database.
- **Query:** Stream Analytics query language, a SQL dialect with temporal functions. Can be extended with JavaScript or C# UDFs and built-in ML functions (anomaly detection).
- **Outputs:** ADLS Gen2 / Blob (Parquet, CSV, JSON, Delta), Azure SQL Database, Synapse, Cosmos DB, Power BI, Event Hubs, Service Bus, Azure Functions, Data Explorer, Fabric.
- Build jobs in the portal, VS Code, or the no-code editor in the Event Hubs blade.

## Windows

Aggregations over a stream need a window. Five types:

| Window | Behaviour | Example |
|---|---|---|
| Tumbling | Fixed size, no overlap, no gaps. Each event belongs to exactly one window | Count per 5 minutes |
| Hopping | Fixed size, moves forward by a hop smaller than the size, so windows overlap | 10-minute average every 5 minutes |
| Sliding | Output only when an event enters or leaves the window, considering the last N time units | Alert when more than 3 errors in any 10 seconds |
| Session | Groups events that arrive close together; closes after a timeout with no events (and a maximum duration) | User sessions on a website |
| Snapshot | Groups events with the same timestamp | Events produced together by one device reading |

```sql
SELECT
    DeviceId,
    AVG(Temperature) AS AvgTemp,
    System.Timestamp() AS WindowEnd
INTO [lake-output]
FROM [iot-input] TIMESTAMP BY EventTime
GROUP BY DeviceId, TUMBLINGWINDOW(minute, 5)
```

## Time handling

- By default the job uses **arrival time** (when the event reached the input). `TIMESTAMP BY` switches to **event time** taken from the payload, which is usually what you want.
- **Late arrival policy:** how long to wait for late events before closing a window.
- **Out-of-order policy:** a tolerance window in which events are reordered.
- Events outside these tolerances are adjusted or dropped, depending on the setting.

## Delivery guarantees

- Processing is **exactly once** within the job.
- Delivery to outputs is **at least once**; duplicates are possible after a failure. Some outputs give exactly-once results, for example Blob/ADLS outputs with path partitioning, or SQL with an upsert-friendly key. Design downstream writes to be idempotent.

## Scaling

- Capacity is measured in **streaming units (SU)**, a mix of CPU and memory. Monitor SU % utilization and add SUs before it stays above about 80%.
- **Partitioning:** a query that is "embarrassingly parallel" (input partitions match output partitions and the query uses `PARTITION BY` or the partition key) scales across SUs.
- Run in a dedicated cluster for higher scale or VNet integration (private endpoints).

## Stream Analytics, Fabric or Databricks

| | Stream Analytics | Fabric Real-Time Intelligence | Databricks Structured Streaming |
|---|---|---|---|
| Language | SQL dialect | Eventstreams (no code) plus KQL | Python, Scala, SQL |
| Strength | Simple, serverless, quick to deploy | Store and query events in Eventhouse, dashboards, Activator alerts | Complex logic, large state, joins with the lakehouse |
| Watch out for | Limited for complex stateful logic | Capacity-based pricing | Cluster or serverless compute to manage and pay for |

## Gotchas

- Without `TIMESTAMP BY`, late events are grouped by arrival, which skews window results.
- Changing a running job's query requires stopping it. Restart with "when last stopped" to avoid gaps.
- Reference data is reloaded on a schedule you configure, not on every change.
