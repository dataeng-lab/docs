# Application Discovery Service

Application Discovery Service collects inventory and usage data from on-premises servers before a migration: CPU, memory, disk, network and the connections between servers. You use it to size EC2 instances and to find out which servers talk to each other and must move together.

:::note
Application Discovery Service has been in maintenance since **November 7, 2025**. It's closed to new customers, and existing customers can keep using it.
:::

## Two ways to collect

| Method | How | What you get |
|--------|-----|--------------|
| **Agentless collector** | A VM in your VMware vCenter | VM inventory and utilization. No process or network-connection data |
| **Discovery agent** | Installed on each server (Linux/Windows, physical or virtual) | Also running processes and network connections between servers, for dependency maps |

- Data is encrypted and stored in your account. It can be exported, or explored with Athena.
- The results feed [Migration Hub](./07-Migration-Hub.md) for grouping servers into applications and planning waves.
