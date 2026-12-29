---
title: Spark & Hadoop Security
---

# Spark & Hadoop Security

Out of the box, Hadoop and Spark trust whatever username the client claims ("simple" authentication) and send
data in clear text. A production cluster needs to configure authentication, authorization, encryption, and audit
explicitly.

## Hadoop ecosystem

| Concern | Mechanism |
|---|---|
| **Authentication** | **Kerberos** for all services and users (`hadoop.security.authentication=kerberos`). See [Kerberos](../02-identity-access/02-kerberos.md) |
| **Delegation tokens** | Short-lived tokens that let jobs act for a user on the cluster without shipping keytabs to every container |
| **Authorization** | HDFS POSIX permissions + ACLs, YARN queue ACLs, **Apache Ranger** policies (HDFS, Hive, HBase, Kafka, ...) with tag-based policies from Atlas |
| **Perimeter** | **Apache Knox** gateway: a single authenticated entry point (SSO/LDAP) to REST APIs and UIs |
| **Encryption in transit** | `hadoop.rpc.protection=privacy` (RPC), `dfs.encrypt.data.transfer=true` (DataNode transfer), HTTPS for web UIs (`dfs.http.policy=HTTPS_ONLY`) |
| **Encryption at rest** | HDFS encryption zones with Hadoop KMS / Ranger KMS |
| **Audit** | Ranger audit (to Solr/HDFS), HDFS audit log |

Also:

- Run services as dedicated OS users (`hdfs`, `yarn`, `hive`), never as root.
- Use the `LinuxContainerExecutor` so that YARN containers run as the submitting user, not as `yarn`.
- Restrict web UIs. They often expose configurations and logs.

## Apache Spark

Spark's security settings are **disabled by default**. The main ones:

### Authentication and RPC encryption

```properties
# Shared-secret authentication between driver, executors and shuffle service
spark.authenticate=true
# (on YARN the secret is generated automatically; on Kubernetes it is generated per application)

# Encrypt RPC traffic (AES-based)
spark.network.crypto.enabled=true

# Encrypt shuffle/spill/cache files written to local disk
spark.io.encryption.enabled=true
```

### Web UI

```properties
spark.ui.filters=com.example.MyAuthFilter    # plug in authentication (e.g. OIDC/Knox filter)
spark.acls.enable=true
spark.ui.view.acls.groups=data-engineers
spark.modify.acls.groups=platform-admins
spark.ssl.ui.enabled=true
spark.redaction.regex=(?i)secret|password|token|access.key
```

The UI's *Environment* tab shows configuration values. Make sure secrets are redacted, or not passed as configs
in the first place.

### Access to storage

- **YARN + HDFS**: Kerberos principal and keytab, with delegation tokens renewed by Spark (`--principal`,
  `--keytab`).
- **Cloud object storage**: give each job an IAM identity instead of access keys.
  - EMR: EMR runtime roles or instance profiles. Lake Formation for fine-grained access.
  - Spark on EKS/GKE/AKS: IRSA / EKS Pod Identity, GKE Workload Identity, Azure Workload Identity, set on the
    driver and executor service accounts.
  - Never put `fs.s3a.access.key` / `fs.s3a.secret.key` in `spark-defaults.conf` or notebooks.

### Spark on Kubernetes

- One namespace and service account per team or application. RBAC so that the driver can create *only* executor
  pods in its namespace.
- Pod security: run as non-root, use a read-only root filesystem where possible, drop Linux capabilities, and
  apply the Pod Security Standards "restricted" profile.
- NetworkPolicies limiting executor egress to the storage endpoints and services the job needs.
- Image provenance: build from minimal base images, scan them (Trivy, Grype), and pin digests.

## Multi-tenant clusters and notebooks

Shared interactive clusters are the riskiest setup: any user who can run arbitrary code on the cluster can
potentially act as the cluster's identity.

- Prefer **per-user identity passthrough** or **isolated compute per user/job** (Databricks Unity Catalog
  standard/dedicated access modes, EMR runtime roles, Dataproc personal clusters).
- Use **fine-grained access control** enforced outside the user's code: Unity Catalog, Lake Formation, Ranger,
  or a governed query engine. Spark code that reads files directly bypasses table-level permissions.
- Disable or restrict direct file-path access (`s3://...`) on governed clusters. Access data through tables.
- Separate production jobs (service principals, job clusters) from interactive exploration.

## Patch and supply chain

- Track CVEs for Hadoop, Spark, Hive, ZooKeeper, and especially transitive JARs (Log4j, Jackson, Netty).
- Pin and scan Python dependencies for PySpark jobs (`pip-audit`, Dependabot). Use a private package mirror.
- Build job artifacts in CI and sign them. Do not `pip install` from the internet at job start in production.

## Further reading

- [Spark Security documentation](https://spark.apache.org/docs/latest/security.html)
- [Hadoop in Secure Mode](https://hadoop.apache.org/docs/stable/hadoop-project-dist/hadoop-common/SecureMode.html)
