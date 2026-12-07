# Best Practices

## SQL

- Small tables instead of larger ones (data denormalization)
- Select with field names instead of `SELECT *`
- Use INNER JOIN instead of WHERE (WHERE creates more combinations => more work)
- Do biggest join and filter per join
- Filter early and big with WHERE
- Partition data (for BigQuery)
  - Partition by ingest time
  - Partition by specified data columns
- LIMIT does not affect performance

## Dataflow

- Handle errors
  - Gracefully catch errors using **Try-Catch** blocks
  - Output errors to a **PCollection** and set the collector for later analysis
  - Think about it as **recycling** the **bad** data
- **How to update existing code?**
