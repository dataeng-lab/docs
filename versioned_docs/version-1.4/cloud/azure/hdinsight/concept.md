- An HDInsight cluster's ability to access files in Data Lake Storage Gen2 is controlled through managed identities
- ACLs aren't inherited, so reapplying ACLs requires updating the ACL on every file and subdirectory
- Spark apps run as sets of processes coordinated by SparkContext
- Apache Livy
- Azure Event Hubs
- ODBC driver for connectivity from tools such as Power BI

## Security

- Security perimeter
- Authentication
  - AD Auth
  - Multi-user
  - RBAC ACL
- Authorization
  - Ranger
- Auditing
  - Azure Monitor
- Encryption
  - At rest: customer key
  - In transit: TLS, IPSec
