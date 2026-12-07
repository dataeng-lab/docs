## Data forms

- text
- stream
- audio
- video
- metadata

## Data can be

- Structured (Microsoft SQL Server, Azure SQL Databases, Azure Data Warehouse)
  - Data have a schema
  - Schema defined at design time
  - React slowly to changes
- Unstructured (Azure Blob Storage, Cosmos DB, HDI)
  - Each element can have its own schema at query time (binary, audio and image file)
  - Key value, document, graph and column database
- Aggregated

## Data engineer must maintain systems that are

- Accurate
- Highly secured
- Constantly available

## On-premise

- Infra
- Licence (per server or per CAL "Client Access Licence")
- Maintenance
- Scalability
- Availability
- Support
- TCO: total cost of ownership (TCO) describes the final cost of owning a given technology.

## On-Cloud

- LCID (language code identifier)
- Lift and shift

## ETL vs ELT

## Azure IoT Hub

- Is the cloud gateway that connects IoT devices. IoT hubs gather data to drive business insights and automation

## Azure Event Hubs

- Provides big-data streaming services.

## Azure Storage

- Types
  - Blob
  - Files
  - Queue
  - Table
- Provides
  - API
  - SDKs in multiple languages
  - PowerShell and Azure CLI
- Supports ACL and POSIX
- All data written to Azure Storage is encrypted by using either Microsoft or customer-managed keys
- Can be accessed via keys or shared access signature

## Cosmos DB

- Globally dis
- Multimodal
- When to use:
  - Need NoSQL for supported API model
  - Planet disb
  - 99,999 resp
  - Response in 10 ms if correctly provisioned
- Stored procedures, triggers and UDFs can be added
- JS API can be used
- Security
  - Supports encryption, IP firewall configurations, and access from virtual networks
  - Data is encrypted automatically
  - User authentication is based on tokens
  - Azure Active Directory provides role-based security

## Azure SQL Database

- Structured data
- Also supports unstructured data like spatial and XML
- Is PaaS
- Provides OLTP that can scale on demand
- When to use
  - Scale up and scale down needed
  - Take advantage of security and available features
  - Easier to maintain than an on-premise server (avoid the risks of capital expenditures)
- How to ingest and process
  - Using SDKs of multiple languages like Java, Python, ...
  - With T-SQL
  - From Azure Data Factory

## AzCopy

- Can copy 1TB
- Splits files than executed 200 GB

## Azure Purview

- source, ingest, prepare, analyze, and consume
