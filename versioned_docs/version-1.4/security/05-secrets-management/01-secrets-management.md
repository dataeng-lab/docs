---
title: Secrets Management
---

# Secrets Management

Pipelines are full of secrets: database passwords, cloud keys, API tokens, OAuth client secrets, Kafka
credentials, keytabs, TLS private keys, encryption keys. Leaked credentials are one of the most common causes of
data breaches, usually because they ended up in Git, a log file, or a notebook.

## Where secrets leak

- **Source code and Git history**: hard-coded passwords, `.env` files, notebooks with outputs, Terraform state.
- **Configuration**: Airflow connections stored in plain text, `spark-defaults.conf`, Docker images, Helm values.
- **Logs and errors**: connection strings printed at startup, stack traces, `--verbose` output, Spark UI
  environment tab.
- **CI/CD**: secrets echoed in build logs, available to pull requests from forks.
- **Sharing**: the same database user reused by ten pipelines, so it can never be rotated safely.

## Principles

1. **Never store secrets in code or images.** Inject them at runtime from a secrets manager.
2. **Prefer no secret at all**: use **workload identity** (AWS IAM roles, GCP Workload Identity, Azure Managed
   Identity, Kubernetes service account token federation) so that the platform issues short-lived credentials
   automatically.
3. **One identity per workload**: each pipeline gets its own credentials, so access can be scoped, audited, and
   revoked individually.
4. **Short-lived over long-lived**: dynamic secrets and tokens that expire in minutes or hours limit the damage
   a leak can do.
5. **Rotate** automatically and regularly, and immediately after any suspected exposure.
6. **Audit** every read of a secret.
7. **Encrypt** secrets at rest, and restrict who can read them (least privilege on secret paths too).

## Tools

| Tool | Strengths |
|---|---|
| **HashiCorp Vault / OpenBao** | Cloud-agnostic, dynamic secrets (databases, cloud IAM), PKI, Transit encryption, many auth methods |
| **AWS Secrets Manager** / **SSM Parameter Store** | Native IAM, automatic rotation for RDS/Redshift |
| **Azure Key Vault** | Secrets, keys, and certificates, with Managed Identity access |
| **Google Secret Manager** | IAM-integrated, versioned, regional replication control |
| **Kubernetes Secrets** | Native, but only base64-encoded by default. Enable etcd encryption, or sync from an external manager with the **External Secrets Operator** / **Secrets Store CSI driver** |
| **Sealed Secrets / SOPS** | Encrypted secrets committed to Git (GitOps) |

## Integrating with data tools

### Airflow

Use a **secrets backend** instead of storing connections in the metadata database:

```ini
[secrets]
backend = airflow.providers.amazon.aws.secrets.secrets_manager.SecretsManagerBackend
backend_kwargs = {"connections_prefix": "airflow/connections", "variables_prefix": "airflow/variables"}
```

Vault (`airflow.providers.hashicorp.secrets.vault.VaultBackend`), GCP, and Azure backends also exist. Tasks then
call `BaseHook.get_connection("orders_db")` as usual.

### Spark / Databricks

- Databricks: **secret scopes** (backed by Azure Key Vault or Databricks) with `dbutils.secrets.get(scope, key)`.
  Values are redacted in notebook output.
- Spark on Kubernetes: mount secrets as files or environment variables
  (`spark.kubernetes.driver.secrets.*`, `spark.kubernetes.executor.secretKeyRef.*`). Do not pass secrets as
  `--conf` values: they show up in the Spark UI and in process listings.
- Mark sensitive configs for redaction: `spark.redaction.regex`, which matches `secret|password|token` by default.

### dbt

Read credentials from environment variables in `profiles.yml`. Never commit real values:

```yaml
prod:
  type: snowflake
  account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
  user: "{{ env_var('DBT_USER') }}"
  private_key_path: "{{ env_var('DBT_PRIVATE_KEY_PATH') }}"
```

### Python

```python
import json, boto3

def get_secret(name: str) -> dict:
    client = boto3.client("secretsmanager")
    return json.loads(client.get_secret_value(SecretId=name)["SecretString"])

db = get_secret("prod/orders-db")   # never print or log this
```

## Prevent and detect leaks

- **Pre-commit hooks and CI scanning**: gitleaks, trufflehog, detect-secrets, GitHub secret scanning with push
  protection.
- **Strip notebook outputs** before committing (`nbstripout`).
- **Log scrubbing**: redaction filters in logging configuration, structured logging that never logs whole config
  objects.
- If a secret leaks: **revoke and rotate first**, then clean the history. Assume it has already been copied:
  bots scan public repositories within minutes.

## Dynamic secrets

Instead of a long-lived password shared by many applications, a secrets manager can **create credentials on
demand**, unique to each client and expiring automatically. See
[Vault Dynamic Secrets](./02-vault-dynamic-secrets.md) for a hands-on PostgreSQL example.
