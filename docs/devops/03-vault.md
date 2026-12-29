---
sidebar_position: 3
title: HashiCorp Vault
---

# HashiCorp Vault

**Vault** stores secrets, generates short-lived ones on demand, and records who asked for what. Applications
authenticate to Vault and get only the secrets their policies allow.

Why you'd want a secrets manager, and how it compares with the cloud ones, is covered in
[Secrets management](../security/05-secrets-management/01-secrets-management.md). This page is about how Vault works.

## How a request works

1. A client logs in through an **auth method** (Kubernetes, OIDC, GitHub, AppRole...).
2. Vault returns a **token** with **policies** attached.
3. The client uses the token to read a **path**.
4. The **secrets engine** mounted at that path returns or generates the secret, often with a **lease**.

**Everything is a path.** Secrets engines, auth methods and configuration are all mounted at paths, and policies
are rules on paths.

## Try it locally

```bash
vault server -dev
```

Dev mode keeps everything in memory, is already unsealed, and prints a root token when it starts. In another
terminal, set `VAULT_ADDR` to the address it shows and run `vault login`, which asks for the token without leaving
it in your shell history. Never use dev mode for real secrets.

## Secrets engines

An engine stores, generates or encrypts data. List the enabled ones with `vault secrets list`.

| Engine | What it does |
|---|---|
| **KV** | Stores static key-value secrets. Version 2 keeps previous versions |
| **Database** | Creates a database user per client, deleted when its lease ends |
| **AWS, GCP, Azure** | Generates short-lived cloud credentials |
| **PKI** | Issues X.509 certificates |
| **Transit** | Encrypts and decrypts data without exposing the key |

Key-value secrets:

```bash
vault kv put secret/airflow/db username=airflow password=-    # "-" reads the value from standard input
vault kv get secret/airflow/db
vault kv get -field=username secret/airflow/db
```

For database credentials, follow the
[dynamic secrets tutorial](../security/05-secrets-management/02-vault-dynamic-secrets.md).

## Leases

Dynamic secrets come with a lease: a duration, and whether it can be renewed. When the lease ends, Vault revokes
the secret.

```bash
vault lease renew  LEASE_ID
vault lease revoke LEASE_ID
vault lease revoke -prefix database/creds/orders-reader   # everything issued by this role
```

## Policies

Policies **deny by default**. A token can do only what a policy explicitly allows:

```hcl title="airflow.hcl"
# KV version 2 adds "data/" to the path used by the API and by policies
path "secret/data/airflow/*" {
  capabilities = ["read"]
}
```

```bash
vault policy write airflow airflow.hcl
```

**Password policies** are something else: they set the length and character rules for the passwords Vault
generates.

## Auth methods

List them with `vault auth list`.

| Method | For |
|---|---|
| **Kubernetes** | Pods, through their service account |
| **JWT/OIDC** | People through SSO, and CI jobs |
| **AWS, GCP, Azure** | Workloads with a cloud identity |
| **AppRole** | Machines with no platform identity |
| **GitHub** | Small teams, by organisation and team |
| **Userpass** | Tests |
| **Token** | The basis of all the others. Avoid creating long-lived ones by hand |

```bash
vault auth enable userpass
vault token create -policy=airflow -ttl=1h
vault token revoke -accessor ACCESSOR
```

## Issue certificates with PKI

The PKI engine acts as a certificate authority. A service asks for a certificate and gets it in the same call,
valid for hours or days, with no manual signing request. For the concepts, see
[TLS and PKI](../security/03-cryptography/02-tls-pki.md#public-key-infrastructure-pki).

The usual setup is a **root** authority that signs an **intermediate** one, and the intermediate issues the
certificates:

```bash
# Root CA
vault secrets enable pki
vault secrets tune -max-lease-ttl=87600h pki
vault write pki/root/generate/internal common_name="Example Root CA" ttl=87600h

# Intermediate CA: create a signing request, have the root sign it, import the result
vault secrets enable -path=pki_int pki
vault secrets tune -max-lease-ttl=43800h pki_int
vault write -field=csr pki_int/intermediate/generate/internal \
    common_name="Example Intermediate CA" > pki_int.csr
vault write -field=certificate pki/root/sign-intermediate \
    csr=@pki_int.csr format=pem_bundle ttl=43800h > pki_int.pem
vault write pki_int/intermediate/set-signed certificate=@pki_int.pem

# Where clients find the CA certificate and the revocation list
vault write pki_int/config/urls \
    issuing_certificates="$VAULT_ADDR/v1/pki_int/ca" \
    crl_distribution_points="$VAULT_ADDR/v1/pki_int/crl"

# A role limits what can be requested
vault write pki_int/roles/example-dot-com \
    allowed_domains=example.com allow_subdomains=true max_ttl=72h

# Issue a certificate
vault write pki_int/issue/example-dot-com common_name=api.example.com
```

The last command returns the certificate **and its private key**, and Vault doesn't keep a copy of the key.

A **certificate revocation list (CRL)** names the certificates cancelled before they expire. With lifetimes of a
few days, you rarely need it.

## Configure Vault with Terraform

Policies, roles and auth methods are configuration, so manage them as code:

```hcl
# Address and token come from VAULT_ADDR and VAULT_TOKEN, never from this file
provider "vault" {}

resource "vault_policy" "airflow" {
  name   = "airflow"
  policy = file("${path.module}/policies/airflow.hcl")
}

resource "vault_github_auth_backend" "github" {
  organization = "my-org"
}

resource "vault_github_team" "data" {
  backend  = vault_github_auth_backend.github.id
  team     = "data-engineers"
  policies = [vault_policy.airflow.name]
}

resource "vault_mount" "pki_int" {
  path                      = "pki_int"
  type                      = "pki"
  default_lease_ttl_seconds = 86400
  max_lease_ttl_seconds     = 157680000
}

resource "vault_pki_secret_backend_role" "example" {
  backend          = vault_mount.pki_int.path
  name             = "example-dot-com"
  allowed_domains  = ["example.com"]
  allow_subdomains = true
  max_ttl          = 259200
}
```

:::warning
Manage the **structure** of Vault with Terraform, not the secret values. A secret written with
`vault_kv_secret_v2` and its `data_json` argument ends up in the Terraform state in plain text.
:::

## Use it from Kubernetes

Pods can log in with their service account and receive secrets as files. See
[Secrets from Vault in Pods](./02-kubernetes/17-csi-secrets-store/README.md).
