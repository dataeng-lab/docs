# Azure Key Vault

Key Vault stores secrets (connection strings, passwords, API keys), encryption keys and TLS certificates, and controls who can use them. Apps fetch what they need at runtime with a managed identity, so no secret lives in code or configuration files.

## What it stores

- **Secrets:** any value up to 25 KB. Versioned; each update creates a new version.
- **Keys:** RSA and EC keys used for encrypt/decrypt, sign/verify and wrap/unwrap. The private key never leaves the vault: you send data to Key Vault to be processed. Used for customer-managed keys in Storage, SQL, Cosmos DB, disks.
- **Certificates:** X.509 certificates with their private keys. Key Vault can create them, import them and renew them automatically with integrated CAs (DigiCert, GlobalSign).

## Tiers

| Option | Keys protected by | Use when |
|---|---|---|
| Standard | Software | Secrets and certificates, most apps |
| Premium | Software or HSM (FIPS 140 Level 3 validated) | You need HSM-backed keys in a shared, multi-tenant service |
| Managed HSM | Dedicated, single-tenant HSM pool | Strict compliance, full control of the key material, high key throughput |

## Access control

- **Azure RBAC (recommended):** the vault uses the same role assignments as the rest of Azure. Data-plane roles include Key Vault Secrets User (read secrets), Key Vault Secrets Officer, Key Vault Crypto User and Key Vault Administrator. Assign per vault, or even per secret.
- **Access policies (legacy):** a per-vault list of permissions. Anyone with Contributor on the vault can edit them and grant themselves access, which is the main reason to switch to RBAC.
- Management (create the vault, change networking) is separate from data access. A Contributor can't read secrets under the RBAC model.

## Protecting the vault

- **Soft delete** is always on: deleted vaults, secrets, keys and certificates can be recovered for 7 to 90 days (90 by default).
- **Purge protection:** stops anyone, even an admin, from permanently deleting before the retention period ends. Required when the vault holds customer-managed keys for other services. Once on, it can't be turned off.
- **Network:** restrict access with the vault firewall, allow trusted Microsoft services, or disable public access and use a **private endpoint**.
- **Logging:** send diagnostic logs (`AuditEvent`) to Log Analytics to see who read which secret and when.

## Using it from apps

- Give the app a [managed identity](./00-entra-id.md) and the Key Vault Secrets User role, then read the secret with an SDK and `DefaultAzureCredential`.
- **Key Vault references** let App Service, Functions and Container Apps pull a secret into an app setting without code: `@Microsoft.KeyVault(SecretUri=https://myvault.vault.azure.net/secrets/DbPassword/)`.
- ARM and Bicep templates can read a secret at deployment time through a parameter file reference (see `samples/example.parameters-dev.json` in [ARM templates and Bicep](../09-Deployment/00-arm-bicep.md)).
- Azure Data Factory, Synapse and Databricks (secret scopes) can read secrets from Key Vault directly.

```bash
az keyvault secret set --vault-name kv-data-prod --name DbPassword --value '...'
az keyvault secret show --vault-name kv-data-prod --name DbPassword --query value -o tsv
```

## Rotation

- Keys: rotation policies create new key versions on a schedule. Services that use the versionless key URI pick up the new version automatically.
- Secrets: rotation is up to you. Key Vault emits Event Grid events (`SecretNearExpiry`) that can trigger a Function to rotate the value.
- Certificates: auto-renewal before expiry when issued through an integrated CA.

## Gotchas

- Key Vault throttles requests per vault. Cache secrets in the app instead of fetching on every request.
- Vault names are global (they become `<name>.vault.azure.net`). A soft-deleted vault keeps its name reserved until purged.
- Use one vault per application and environment. A shared vault for everything makes access control and blast radius worse.
