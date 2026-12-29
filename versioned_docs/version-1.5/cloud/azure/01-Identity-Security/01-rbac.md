# Azure RBAC

Azure role-based access control (RBAC) decides who can do what on Azure resources. You never grant permissions directly: you assign a role to an identity at a scope, and Azure Resource Manager checks those assignments on every request.

## Role assignment

A role assignment has three parts:

- **Security principal:** who. A user, group, service principal or managed identity. Assign to groups rather than individuals.
- **Role definition:** what. A list of allowed actions, such as `Microsoft.Storage/storageAccounts/read`.
- **Scope:** where. A management group, subscription, resource group or single resource.

## Scope and inheritance

- Scopes form a tree: management group → subscription → resource group → resource.
- An assignment applies to its scope and everything below it. Contributor on a subscription is Contributor on every resource group and resource in it.
- Permissions add up: if one assignment allows an action, it's allowed, unless a deny assignment blocks it.
- Assign at the narrowest scope that works. Changes can take a few minutes to apply.

## Built-in roles

| Role | Can do |
|---|---|
| **Owner** | Everything, including granting access to others |
| **Contributor** | Create and manage all resources, but not grant access |
| **Reader** | View resources, nothing else |
| **User Access Administrator** | Manage access (role assignments) only |
| **Role Based Access Control Administrator** | Manage role assignments, optionally limited by conditions to certain roles or principals; safer than User Access Administrator |

There are hundreds of service-specific roles as well, such as Virtual Machine Contributor, Key Vault Secrets User or Storage Blob Data Contributor. Pick the most specific one.

## Control plane vs data plane

- **Control plane** actions (`Actions`) manage the resource: create a storage account, change its settings, delete it.
- **Data plane** actions (`DataActions`) touch the data inside: read a blob, send a message to a queue, read a secret.
- Owner and Contributor are control-plane roles. A Contributor on a storage account can't read blobs through Entra ID authentication unless they also have a data role such as **Storage Blob Data Reader**. They can, however, list the account keys (a control-plane action) and read data with those, which is one reason to disable shared key access.
- Same idea for Key Vault (Key Vault Secrets User), Cosmos DB, Service Bus, Event Hubs.

## Custom roles

When no built-in role fits, define one in JSON and make it assignable at chosen scopes:

```json
{
  "Name": "VM Operator",
  "Description": "Start, stop and restart VMs, nothing else.",
  "Actions": [
    "Microsoft.Compute/virtualMachines/read",
    "Microsoft.Compute/virtualMachines/start/action",
    "Microsoft.Compute/virtualMachines/powerOff/action",
    "Microsoft.Compute/virtualMachines/restart/action"
  ],
  "NotActions": [],
  "DataActions": [],
  "NotDataActions": [],
  "AssignableScopes": ["/subscriptions/<subscription-id>"]
}
```

- `NotActions` subtracts from `Actions` within the role. It isn't a deny: another role can still grant the action.
- Create it with `az role definition create --role-definition vm-operator.json`.

## Deny assignments and conditions

- **Deny assignments** block actions even when a role allows them. You can't create them directly; Azure creates them for managed applications and deployment stacks.
- **Conditions (ABAC):** add a condition to a role assignment, e.g. "Storage Blob Data Reader only on blobs tagged `project=alpha`", or "this RBAC Administrator may only assign these two roles".

## Privileged Identity Management

With PIM (Entra ID P2), a role assignment can be:

- **Eligible:** the user must activate it, for a limited time, with justification, MFA and optional approval.
- **Active:** always on, optionally with an end date.

Use eligible assignments for Owner, User Access Administrator and other high-privilege roles.

## Useful commands

```bash
# Grant a group Reader on a resource group
az role assignment create \
  --assignee <group-object-id> \
  --role Reader \
  --scope /subscriptions/<sub-id>/resourceGroups/rg-data

# What can this principal do here?
az role assignment list --assignee <object-id> --all -o table
```

## Gotchas

- Entra roles (Global Administrator) and Azure RBAC roles are separate. See [Microsoft Entra ID](./00-entra-id.md).
- There is a limit on role assignments per subscription (several thousand). Assigning to groups keeps you well below it.
- RBAC doesn't stop deletion by an Owner. Use [resource locks](../08-Management-Governance/01-governance.md) for that.
