## Shared responsibility

- Responsibility is shared between the cloud provider and consumer
  - IaaS
  - PaaS
  - SaaS

- Consumer is always responsible for
  - Devices used to connect to the cloud
  - Data and information stored
  - The accounts and identities of people, services and devices used by the organization
- Provider is always responsible for
  - Physical hosts
  - Physical network
  - Physical datacenters

## Cloud models

- Private
- Public
- Hybrid
- Multi-cloud

- What is Azure Arc and Azure VMware?

## Cost

- Capital expenditure (CapEx)
- Operational expenditure (OpEx)

## Tools to interact with Azure

- Azure portal
- Cloud Shell
  - Supports PowerShell and Bash
- Azure CLI

## Manage services in Azure and on-premise

- Azure Arc
  - Simplifies governance and management by delivering a consistent multi-cloud and on-premises management platform
  - It can manage
    - servers
    - k8s clusters
    - SQL servers
    - VMs
- Azure data services

## Provision resources

- Azure Resource Manager

## Monitor

- Azure Advisor
  - Evaluates resources and makes recommendations to help improve the usage of the resources
- Azure Service Health
  - Helps you keep track of Azure resources, both your specifically deployed resources and the overall status of Azure
  - Combines three services:
    - Azure status
    - Service Health
    - Resource Health
- Azure Monitor
  - Collects, analyzes, visualizes and acts on data
  - Can monitor resources on Azure, on-premise and multi-cloud
- Azure Log Analytics
- Azure Monitor Alerts

- Application Insights:
  - Monitors your web applications
  - Can monitor applications running on Azure, on-premise and multi-cloud

## Azure Blueprints

- Standardize cloud subscription or environment deployment
- Each component is known as an artifact
- No additional parameters are required

## Azure Policy

- How to ensure that resources stay compliant
- Types
  - individual policies
  - group policies (initiatives)
- Can be set on
  - resource
  - resource group
  - subscription
- Are inherited

## Azure locks

- Prevent a resource from being deleted or changed
- Can be applied to a resource, a resource group or even a subscription
- Locks are inherited

## Service Trust Portal

- Portal that gives access to various tools, content and resources about Microsoft privacy, security and compliance
