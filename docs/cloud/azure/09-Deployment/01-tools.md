# Tools

All Azure tools talk to the same Azure Resource Manager API, so pick by habit and task: the portal to explore, the CLI or PowerShell to script, Bicep or Terraform for anything you want to repeat.

## Azure portal

The web console at `portal.azure.com`. Good for discovery, one-off changes and dashboards. Every blade has an option to export the resource as a template, which is useful to learn the JSON or Bicep for a resource.

## Cloud Shell

- A browser shell with Bash or PowerShell, already signed in, with the Azure CLI, Azure PowerShell, Terraform, kubectl, git and editors installed.
- Start it ephemeral (nothing kept between sessions) or attach an Azure Files share to keep your home directory.
- Can be connected to a VNet to reach private resources.

## Azure CLI

Cross-platform, `az <group> <command>`. Install from Microsoft's packages (Homebrew, apt, MSI), not from pip.

```bash
az login                                   # browser or device-code sign-in
az account list -o table                   # subscriptions you can see
az account set --subscription "Data-Prod"  # pick one

az group create --name rg-demo --location westeurope
az storage account create -g rg-demo -n demostore123 --sku Standard_LRS

# --query uses JMESPath; -o picks the output format (json, table, tsv, yaml)
az vm list --query "[?location=='westeurope'].{name:name, rg:resourceGroup}" -o table
```

- `az configure --defaults group=rg-demo location=westeurope` saves typing.
- `az interactive` gives autocompletion and inline help.
- In scripts and pipelines, sign in with a managed identity (`az login --identity`) or workload identity federation instead of a client secret.

## Azure PowerShell

The `Az` module, `Verb-AzNoun` cmdlets. Natural if you already work in PowerShell, and objects are easier to pipe than CLI JSON.

```powershell
Install-Module Az -Scope CurrentUser
Connect-AzAccount
Set-AzContext -Subscription "Data-Prod"
New-AzResourceGroup -Name rg-demo -Location westeurope
```

The old `AzureRM` module is retired; use `Az`.

## Azure Developer CLI

`azd` scaffolds, provisions (Bicep or Terraform) and deploys an application from a template in one command (`azd up`). Handy for app teams and demos.

## SDKs and authentication

- SDKs for .NET, Java, Python, JavaScript, Go and others, split into management libraries (create resources) and data-plane client libraries (read blobs, send messages).
- Use `DefaultAzureCredential` from the Azure Identity library. It tries, in order, environment variables, workload identity, managed identity, then developer sign-ins (Azure CLI, Azure PowerShell, azd, Visual Studio/VS Code). The same code then works on a laptop and in Azure without changes.

```python
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

client = BlobServiceClient(
    "https://demostore123.blob.core.windows.net",
    credential=DefaultAzureCredential(),
)
for c in client.list_containers():
    print(c.name)
```

## Storage tools

- **AzCopy:** command-line tool for fast, parallel copies to, from and between storage accounts (and from S3 or Google Cloud Storage). Supports sync, resume and Entra ID or SAS authentication.
- **Azure Storage Explorer:** desktop app to browse blobs, files, queues and tables, manage ACLs on Data Lake Storage and generate SAS tokens.

See [Storage accounts](../02-Storage/00-storage-account.md).
