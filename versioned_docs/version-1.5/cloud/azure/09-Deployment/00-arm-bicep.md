# ARM templates and Bicep

ARM templates are JSON files that describe Azure resources declaratively; Azure Resource Manager deploys them and works out the order. Bicep is a simpler language that compiles to ARM JSON and is what Microsoft recommends for new work. Use either to make environments reproducible instead of clicking through the portal.

## ARM template structure

```json
{
  "$schema": "https://schema.management.azure.com/schemas/2019-04-01/deploymentTemplate.json#",
  "contentVersion": "1.0.0.0",
  "parameters": {},
  "variables": {},
  "functions": [],
  "resources": [],
  "outputs": {}
}
```

- **$schema:** the template language version and the deployment scope (the schema differs for subscription, management group and tenant deployments).
- **contentVersion:** your own version number for the template.
- **parameters:** values supplied at deployment time, with type (`string`, `int`, `bool`, `object`, `array`, `securestring`, `secureobject`), defaults, allowed values and length limits.
- **variables:** values computed once and reused, e.g. a unique resource name.
- **functions:** user-defined functions, rarely needed.
- **resources:** what to deploy. Each has `type`, `apiVersion`, `name`, `location` and `properties`.
- **outputs:** values returned after deployment, such as a connection string or resource ID.

## Expressions and functions

- Anything in square brackets is evaluated: `"[concat(parameters('storageName'), uniqueString(resourceGroup().id))]"`.
- Common functions: `resourceGroup()`, `subscription()`, `resourceId()`, `reference()`, `uniqueString()`, `concat()`, `format()`, `if()`, `listKeys()`.
- `uniqueString(resourceGroup().id)` gives a stable 13-character hash, handy for globally unique names.

## Dependencies and loops

- Resource Manager deploys resources in parallel unless one depends on another. It infers dependencies from `reference()` and `resourceId()` calls; add `dependsOn` only when it can't.
- **copy** deploys a resource (or property) several times. `copyIndex()` gives the iteration number. A resource can depend on the whole loop by its copy name. See `samples/copy.json`.

## Parameters and secrets

- Pass parameters inline or in a **parameter file** (`deploymentParameters.json` schema).
- A parameter file can pull a `securestring` from Key Vault at deploy time instead of storing it, as in `samples/example.parameters-dev.json`. The deploying identity needs access to the vault, and the vault needs "enabled for template deployment".

## Scopes and modes

- **Scopes:** resource group (`az deployment group create`), subscription (`az deployment sub create`), management group (`az deployment mg create`), tenant (`az deployment tenant create`). Subscription scope is used to create resource groups, policies and role assignments.
- **Incremental mode (default):** adds and updates the resources in the template and leaves everything else in the resource group alone.
- **Complete mode:** also deletes resources in the resource group that aren't in the template. Easy to wipe out resources by mistake; deployment stacks are a safer way to manage deletion.
- **what-if:** preview the changes before deploying: `az deployment group what-if ...`.

## Bicep

Bicep compiles to ARM JSON (`az bicep build`), supports everything ARM does on day one, and is much easier to read. The storage account from `samples/example.json` in Bicep:

```bicep
@minLength(3)
@maxLength(11)
param storagePrefix string

@allowed([
  'Standard_LRS'
  'Standard_GRS'
  'Standard_ZRS'
])
param storageSku string = 'Standard_LRS'

param location string = resourceGroup().location

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: '${storagePrefix}${uniqueString(resourceGroup().id)}'
  location: location
  kind: 'StorageV2'
  sku: {
    name: storageSku
  }
  properties: {
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
  }
}

output storageId string = storage.id
```

```bash
az deployment group create -g rg-demo --template-file main.bicep --parameters storagePrefix=demo
```

- No `dependsOn` in most cases: referencing `storage.id` or `storage.name` creates the dependency.
- **Loops and conditions:** `[for i in range(0, 3): {...}]` and `if (deployStorage)`.
- **Modules:** split templates into reusable files, or use published modules from a registry (Azure Verified Modules).
- **Parameter files:** `.bicepparam` files with type checking.
- `existing` keyword: reference a resource that's already deployed without managing it.

## Template specs and deployment stacks

- **Template specs:** store templates as versioned Azure resources so teams deploy approved templates with RBAC on who can use them.
- **Deployment stacks:** manage a set of resources as one unit. When a resource is removed from the template, the stack can delete or detach it (`--action-on-unmanage`). **Deny settings** stop anyone from modifying or deleting the managed resources outside the stack. Stacks are the replacement for Azure Blueprints.

## Other options

- **Terraform** with the `azurerm` (and `azapi`) providers is the common multi-cloud choice. It keeps its own state file instead of relying on ARM deployment history.
- Quickstart templates: [Azure Quickstart Templates on GitHub](https://github.com/Azure/azure-quickstart-templates).
- Editor support: the Bicep extension for VS Code (IntelliSense, validation, visualizer).

## Samples in this folder

| File | What it shows |
|---|---|
| `samples/example.json` | Storage account with parameters (`allowedValues`, `minLength`), a `securestring` and `uniqueString()` naming |
| `samples/example.parameters-dev.json` | Parameter file, including a secret read from Key Vault |
| `samples/copy.json` | A `copy` loop creating several storage accounts, and a Data Factory that depends on the loop |
| `samples/output.json` | Template with no resources that just returns an output |
| `samples/spark-cluster.json`, `samples/test.json` | HDInsight Spark (and Interactive Hive) clusters in a VNet with a managed identity and ADLS Gen2 storage |
| `samples/ps-deploy.ps1` | Deploying `example.json` with Azure PowerShell |
| `test.sh` | Deploying with the Azure CLI, a parameter file and an inline override |

The HDInsight samples use old API and component versions; treat them as structure examples, not ready-to-run templates.

## Gotchas

- Storage account names must be 3 to 24 lowercase letters and digits, globally unique. Keep the prefix short when you append `uniqueString()` (13 characters).
- Templates don't roll back automatically on failure: resources deployed before the error stay.
- Default values in templates for passwords end up in source control. Use `securestring` parameters without defaults and Key Vault references.
