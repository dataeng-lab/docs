# Core concepts

## Data format

- Structured (relational DB)
- Semi-structured (JSON, CSV, ...)
- Unstructured (images, videos, audio, binary files, ...)

## Databases

- Relational
- NoSQL
  - Key-value
  - Document: a specific form of key-value
  - Column oriented: uses column families to group a set of columns
  - Graph: stores entities as nodes and links to define relationships between them

## Transactional processing

- Online Transactional Processing (OLTP)
  - Uses databases optimized for read and write
  - Requires a system with ACID
  - Used to support live applications called LOB (line of business)

## Analytic processing

- Read only
- Rely on vast volumes of historical data or system metrics
- **Data warehouses** are an established way to store data in a relational schema that is optimized for read operations – primarily queries to support reporting and data visualization. The data warehouse schema may require some denormalization of data in an OLTP data source (introducing some duplication to make queries perform faster) (Source Azure)
- Online analytical processing (OLAP)

## Data roles and services

### Roles

- Database administrator
- Data engineer
- Data analyst

### Services

- Azure SQL
  - Azure SQL Database: fully managed database (PaaS)
  - Azure SQL Managed Instance: a hosted instance of SQL Server
  - Azure Database VM: a virtual machine with SQL Server installed
- Open source databases
  - MySQL
  - MariaDB: optimized version of MySQL and compatible with Oracle
  - PostgreSQL: hybrid relational-object database
- Azure Cosmos DB
  - Allows storing data in:
    - Document format (JSON)
    - Graph
    - Key-value pair
    - Column families
  - Compatible APIs
- Azure Storage
  - Blob container
  - File share
  - Table: key-value

- Data Factory
  - Create and schedule data pipelines
  - Used to create ETL
  - Can interact with other storage types
- Azure Synapse Analytics
- HDInsight
- Databricks
- Azure Stream Analytics
- Azure Purview
- Power BI
