---
title: Vault Dynamic Secrets
---

# Vault Dynamic Secrets with PostgreSQL

Isolating secrets from code is standard practice: applications should get credentials at runtime without knowing
where they come from. **HashiCorp Vault** centralises secrets, and with its **database secrets engine** it can go
further, generating a **unique, short-lived database user** for each application or job.

For how Vault works in general, see [HashiCorp Vault](../../devops/03-vault.md).

In this tutorial we configure Vault to issue dynamic credentials for PostgreSQL, then use them from Python.

## Why dynamic secrets

Static, shared database passwords leak in many ways:

- Applications log their configuration, which ends up in files or central logging systems (Elasticsearch, Loki)
  readable by many people.
- Credentials appear in exception tracebacks, crash reports sent to external monitoring tools, or debug
  endpoints.
- Several applications often share the same credentials. Rotating the password then breaks all of them, so it
  never gets rotated. If one application is compromised, every system using that password is exposed.

With dynamic secrets:

- each client gets **its own** username and password, so audit logs show exactly which job did what,
- credentials **expire automatically** when their lease ends, and Vault drops the database role,
- a leaked credential is short-lived and can be **revoked individually** without affecting other applications.

> A dynamic secret is generated on demand and is unique to a client, instead of a static secret, which is defined
> ahead of time and shared. Vault associates each dynamic secret with a lease and automatically destroys the
> credentials when the lease expires. ([HashiCorp](https://developer.hashicorp.com/vault/docs/secrets/databases))

## Prerequisites

- A running Vault server and the `vault` CLI, authenticated with a token that can configure secrets engines. For
  a local lab, `vault server -dev` is enough. On Kubernetes, use the official Helm chart:

```bash
helm repo add hashicorp https://helm.releases.hashicorp.com
helm install vault hashicorp/vault --set "server.dev.enabled=true"
```

- A PostgreSQL server. On Kubernetes, for example:

```bash
helm install postgres oci://registry-1.docker.io/bitnamicharts/postgresql
export PGPASSWORD=$(kubectl get secret postgres-postgresql \
  -o jsonpath="{.data.postgres-password}" | base64 -d)
kubectl port-forward svc/postgres-postgresql 5432:5432
```

In the rest of this tutorial, PostgreSQL is reachable by Vault at `postgres-postgresql:5432` and by your laptop at
`localhost:5432`, with the admin user `postgres`.

:::warning
The `dev` modes above store data in memory and use insecure defaults. Use them for learning only.
:::

## 1. Create a database and a table

```bash
psql -h localhost -p 5432 -U postgres -c "CREATE DATABASE dbtest;"
psql -h localhost -p 5432 -U postgres -d dbtest \
  -c "CREATE TABLE orders (id serial PRIMARY KEY, amount numeric); INSERT INTO orders (amount) VALUES (10), (25);"
```

## 2. Create a dedicated user for Vault

Do not give Vault the `postgres` superuser. Create a role that can only manage the users it issues:

```sql
-- connected to dbtest as postgres
CREATE ROLE vault_admin WITH LOGIN PASSWORD 'change-me' CREATEROLE;
GRANT ALL PRIVILEGES ON DATABASE dbtest TO vault_admin;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO vault_admin WITH GRANT OPTION;
```

## 3. Enable and configure the database secrets engine

```bash
vault secrets enable database

vault write database/config/dbtest \
    plugin_name="postgresql-database-plugin" \
    allowed_roles="orders-reader" \
    connection_url="postgresql://{{username}}:{{password}}@postgres-postgresql:5432/dbtest" \
    username="vault_admin" \
    password="change-me" \
    password_authentication="scram-sha-256"

# Rotate the vault_admin password so that only Vault knows it
vault write -force database/rotate-root/dbtest
```

`{{username}}` and `{{password}}` are template placeholders that Vault fills in itself. Leave them as they are.

## 4. Create a role

A Vault **role** maps a name to the SQL Vault runs when it creates credentials. Here, `orders-reader` creates a
login that can only `SELECT` from the `public` schema, valid for 1 hour by default and 24 hours at most:

```bash
vault write database/roles/orders-reader \
    db_name="dbtest" \
    creation_statements="CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}'; \
        GRANT SELECT ON ALL TABLES IN SCHEMA public TO \"{{name}}\";" \
    revocation_statements="REVOKE ALL ON ALL TABLES IN SCHEMA public FROM \"{{name}}\"; DROP ROLE IF EXISTS \"{{name}}\";" \
    default_ttl="1h" \
    max_ttl="24h"
```

## 5. Request credentials

```bash
vault read database/creds/orders-reader
```

```
Key                Value
---                -----
lease_id           database/creds/orders-reader/2f6a614c-4aa2-7b19-24b9-ad944a8d4de6
lease_duration     1h
lease_renewable    true
password           A1a-xYz...
username           v-token-orders-r-8Hj2kL9...
```

Each call returns a **new** user. You can inspect, renew, or revoke the lease:

```bash
vault lease renew  database/creds/orders-reader/2f6a614c-...
vault lease revoke database/creds/orders-reader/2f6a614c-...   # the DB role is dropped immediately
vault lease revoke -prefix database/creds/orders-reader        # revoke all, e.g. after an incident
```

## 6. Restrict who can request credentials

Grant applications a policy that allows reading only their role:

```hcl
# orders-etl.hcl
path "database/creds/orders-reader" {
  capabilities = ["read"]
}
```

```bash
vault policy write orders-etl orders-etl.hcl
```

Attach the policy to the application's identity through an auth method: **Kubernetes** (service account),
**AppRole**, **AWS IAM**, **JWT/OIDC** (for example from CI). Avoid long-lived Vault tokens.

## 7. Use the credentials from Python

Install the clients:

```bash
pip install hvac "psycopg[binary]"
```

```python
import os
import hvac
import psycopg

# Authenticate to Vault. In Kubernetes, prefer the Kubernetes auth method:
#   client.auth.kubernetes.login(role="orders-etl", jwt=open(SA_TOKEN_PATH).read())
client = hvac.Client(url=os.environ["VAULT_ADDR"], token=os.environ["VAULT_TOKEN"])
assert client.is_authenticated()

# Ask Vault for fresh, short-lived database credentials
secret = client.secrets.database.generate_credentials(name="orders-reader")
creds = secret["data"]
lease_id = secret["lease_id"]

try:
    with psycopg.connect(
        host=os.environ.get("PGHOST", "localhost"),
        port=5432,
        dbname="dbtest",
        user=creds["username"],
        password=creds["password"],
        sslmode="prefer",   # use verify-full with a CA certificate outside a lab
    ) as conn:
        rows = conn.execute("SELECT id, amount FROM orders").fetchall()
        print(rows)
finally:
    # Revoke as soon as the job is done instead of waiting for the TTL
    client.sys.revoke_lease(lease_id)
```

For long-running services, renew the lease before it expires (`client.sys.renew_lease(lease_id)`), or let a
**Vault Agent** sidecar render and refresh credentials into a file that the application reads.

## Going further

- **Vault Agent / Vault Secrets Operator** inject secrets into Kubernetes pods without code changes.
- Other dynamic engines: **AWS/GCP/Azure** (short-lived cloud credentials), **Kafka** (via plugins),
  **MongoDB, MySQL, Snowflake, Redshift**.
- Airflow can read connections from Vault through `VaultBackend` (see
  [Secrets Management](./01-secrets-management.md#airflow)).
- Connection pools: make sure pooled connections are recycled before the credential expires.
