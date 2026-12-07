# DynamoDB

- Managed service
- Made of tables (no databases to create)
- Each table needs a primary key, set at creation
- A table can hold an unlimited number of items (rows)
- Items have **attributes** (can be added over time, can be null)
- Max item size: **400 KB**
- Data types:
  - **Scalar types:** String, Number, Binary, Boolean, Null
  - **Document Types:** List, Map
  - **Set Types:** String set, Number Set, Binary Set

## Primary Keys

- **Option 1: Partition key only (Hash)**
  - Must be unique per item
  - Must be **diverse** so data gets distributed

- **Option 2: Partition Key + Sort Key**
  - The combination must be unique
  - Data is grouped by partition key
  - Sort key == range key

## Anti-Pattern

- App already written for a traditional relational database => use RDS instead
- Joins or complex transactions
- Binary Large Objects (BLOB) => store in S3, metadata in DynamoDB

- When creating a table, you must provide:
  - **Read Capacity Units:** read throughput
    - How do we compute it?
  - **Write Capacity Units:** write throughput
    - **One write capacity unit:** one write per second for an item up to 1 KB

## Partitions

- You start with one partition
- Each partition:
  - Max ***3000 RCU / 1000 WCU***
  - Max ***10 GB***

- Number of partitions:
  - By capacity => `(TOTAL RCU / 3000) + (TOTAL WCU / 1000)`
  - By size => `(TOTAL table size / 10 GB)`
  - Total partitions = `CEILING(MAX(Capacity, Size))`

- **WCU and RCU are spread evenly across partitions**

## Auto Scaling
