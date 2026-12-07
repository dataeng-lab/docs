# BigQuery

- Fully managed serverless data warehouse
- Provides storage and analytics at the same time
- Deals with
  - Storage:
    - Data is stored in structured tables
    - Replicated, distributed storage
  - Ingestion
  - Querying
- Pay-as-you-go pricing model
- Encryption at rest by default
- Supports ***SQL***
- Near real-time query analysis
- Accepts batch and streaming
- Can be used for storage and analysis
- Tables are immutable and are optimized for reading and appending data, not for updating
- Replicated and durable
- Is columnar
- Built-in machine learning models
- Supports repeated columns and nested schemas
- Supports views and materialized views
- Policy tags are used to hide or obfuscate a column

## Query types

- Native tables
- Federated queries
  - BigQuery creates a temporary table to query the data. It's retained for 24h, so if you run the exact same query again, and if the results would not be different, then BigQuery will simply return a pointer to the cached results

## IAM

- Control can be done by project, dataset, tables, views or columns
- Has predefined roles ...
- Sharding dataset
- Views can be used to restrict access to some data
- Supports primitive roles for project-level access

## Cache

- Enabled by default
- Are per user
- No charge for queries executed from the cache

## Partition

- Types
  - Ingestion-time partitioned
  - Partition by specific timestamp/date column
  - Range partition (integer-type column)
- Best practice is to ensure that the partition column is always used when querying

## Clustering

- ??

## UDF

- Combine JavaScript with SQL
- Allow more complex operations like loops, combinations, ...

## Pricing

- Charged for: storage, querying and streaming inserts
- No charge for batch loading
- **Flat rate ??**

## Import and export data to BigQuery

- Load
  - Command

    ```bash
    bq load names.baby_names gs://(YOUR_BUCKET)/names/yob*.txt Name:STRING,Gender:STRING,Number:INTEGER
    ```

- Export
  - BigQuery `<=>` BigQuery
  - Table data can only be exported to **GCS** in one of these formats: CSV, JSON, Avro
  - To get data from **Dataproc**, a connector is installed by default in Dataproc and the data will be exported to GSP then to bucket will be read from BigQuery
  - Can only export up to 1 GB
  - Command

    ```bash
    bq extract 'projectid:dataset.table' gs://bucket_name/folder/object_name
    ```

## Monitor & Logging

- Monitoring allows you to visualize:
  - Metrics (alert on metric)
  - Performance
  - Resource capacity/usage (slots)
- Logging:
  Who is doing what (shows actions history)

- What do colors mean in query details?

## bq tool

- Create dataset

  ```bash
  bq mk --dataset ds_name
  ```

- Select from table

  ```bash
  bq query --use_legacy_sql=false 'select * from ds_result.top_qsts'
  ```

## BigQuery ML

- ML model in two steps:
  - Build the model
  - Train the model
- Manually or automatically control hyperparameters
- Supports
  - Supervised
  - Unsupervised
- Steps
  - Extract, transform and load data into BigQuery
  - Select and preprocess features
  - Create the model inside BigQuery
  - Evaluate the performance of the trained model
  - Use the model to make predictions
