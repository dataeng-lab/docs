# Dataprep

- Intelligent data preparation
- Serverless
- Is not a Google product (partner **Trifacta** product)
- Supports:
  - CSV, JSON, Avro, ...
  - Output: CSV, JSON, BigQuery and the file can be compressed or uncompressed

- **IAM**
  - **dataprep.projects.user:** allows users to run Cloud Dataprep
  - **dataprep.serviceAgent:** gives access to:
    - Storage (GCS)
    - Datasets (BQ)
    - Workflow (Dataflow)
