# Cloud Spanner

- **Features**
  - Fully managed
  - Highly scalable and available
  - Relational database

- **What is it used for**
  - Mission-critical databases that need strong ACID
  - Wide-scale availability
  - Support SQL
  - It's ***horizontally*** scalable (more nodes) vs vertical (RAM and CPU)
- **IAM**
  - Project, instance or database level
  - Role/Spanner
    - Admin
    - Database Admin: create/edit/delete and grant access to databases
    - Reader: read/execute database/schema
    - Viewer: view instances and databases
- Interleave table
- Avoid hotspotting
  - No sequential numbers with ID
  - No timestamps (also sequential)
  - Use descending order timestamp if it is required

- Distinguished from Cloud SQL by its **global consistency and size**
- Secondary indexes
  - Allow you to search quickly for values
  - Adding an index to an existing table doesn't lock the table
