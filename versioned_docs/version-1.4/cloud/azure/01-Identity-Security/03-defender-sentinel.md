# Defender for Cloud and Sentinel

Microsoft Defender for Cloud tells you how well your cloud resources are configured and detects threats against them. Microsoft Sentinel is the SIEM that collects security logs from everywhere, correlates them into incidents and automates the response. Defender for Cloud finds problems on your resources; Sentinel is where a security team investigates across all sources.

:::note
**Azure Security Center** and **Azure Defender** were merged and renamed **Microsoft Defender for Cloud** in 2021.
:::

## Defender for Cloud

It has two halves.

### Posture management (CSPM)

- **Secure score:** a percentage based on how many security recommendations you've fixed, per subscription and overall.
- **Recommendations:** concrete fixes such as "storage accounts should restrict network access" or "MFA should be enabled on accounts with owner permissions", each with steps or a quick fix.
- **Regulatory compliance:** maps your resources against standards like the Microsoft cloud security benchmark, CIS, PCI DSS and ISO 27001.
- **Foundational CSPM** is free and on by default. **Defender CSPM** (paid) adds attack path analysis, a cloud security graph you can query, agentless vulnerability scanning and data-aware posture.
- Works across clouds: connect AWS accounts and GCP projects to get the same recommendations there.

### Workload protection (CWP)

Paid plans you turn on per subscription and resource type:

| Plan | Protects against |
|---|---|
| Defender for Servers | Vulnerabilities, missing patches, malware; includes Microsoft Defender for Endpoint |
| Defender for Storage | Unusual access, data exfiltration, malware in uploaded blobs (malware scanning) |
| Defender for Databases | SQL injection, suspicious logins and access on SQL, PostgreSQL, MySQL, Cosmos DB |
| Defender for Containers | Image vulnerabilities in registries, runtime threats in AKS and other Kubernetes clusters |
| Defender for Key Vault, App Service, Resource Manager, APIs | Suspicious operations on those services |

Alerts show up in Defender for Cloud and can be streamed to Sentinel or another SIEM.

## Microsoft Sentinel

- Cloud-native SIEM and SOAR built on a **Log Analytics workspace**. You pay for data ingested and retained.
- **Data connectors:** Entra ID sign-ins, Azure activity, Defender alerts, Microsoft 365, AWS CloudTrail, firewalls and other appliances via syslog/CEF, and many SaaS sources.
- **Analytics rules:** scheduled KQL queries and built-in detections that turn matching events into alerts and group them into **incidents**.
- **Investigation and hunting:** KQL queries, an entity graph, notebooks.
- **Automation:** automation rules (assign, tag, close incidents) and **playbooks** built on Logic Apps (block a user, isolate a VM, open a ticket).
- **Content hub:** packaged connectors, rules and workbooks per product.

Microsoft is moving the Sentinel experience into the unified Microsoft Defender portal, so expect the navigation to change. The concepts above are the same.

## Where other security services live

- Network Security Groups, Azure Firewall, DDoS Protection and WAF: [Network security](../04-Network/03-network-security.md).
- Identity protection, Conditional Access, PIM: [Microsoft Entra ID](./00-entra-id.md).
- Secrets and keys: [Key Vault](./02-key-vault.md).
- Policy-based compliance: [Governance](../08-Management-Governance/01-governance.md).
