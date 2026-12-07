# Basics

- [Compute](#compute)
  - [App Engine](#apengine)
  - [Compute Engine](#computeangine)
  - [Kubernetes Engine](#kubernetes)
  - [Cloud Functions](#functions)
- [Network](#network)
- [Data Transfer](#datatransefert)

## Compute <a name="compute"></a>

### App Engine <a name="apengine"></a>

- Is PaaS (Platform as a Service)
- Auto scaling and load balancing
- Two environments:
  - Standard
  - Flexible

### Compute Engine <a name="computeangine"></a>

- Is IaaS (Infrastructure as a Service)
- Scalable and high-performance VMs
- Two types of instance groups:
  - Managed: collection of instances that are identical
  - Unmanaged: collection of instances with different configs
- For each VM that runs for more than 25% of a month, Compute Engine automatically applies a discount for every additional minute

### Cloud Functions <a name="functions"></a>

- Runs in response to events
- Serverless
- Pay for CPU and RAM
- Each function gets an HTTP endpoint

## Network <a name="network"></a>

- Composed of locations
- Locations are divided into regions
- Regions are composed of zones

![locations](./screenshots/archi/locations.png) Source: GCP

### VPC

Is a secure, individual, private cloud-computing model hosted within a public cloud.

### Load Balancer

### Cloud CDN

- Accelerates delivery from Compute Engine and Cloud Storage
- Lower latency

## Data Transfer <a name="datatransefert"></a>

- **Data Transfer Appliance**
  - Transfers data from external storage to the cloud
- **Data Transfer Appliance**
  - Transfers data from cloud to cloud

## Serverless

- Cloud Functions
- Cloud Run

## Hierarchy

- Resource
  - Belongs to only one project
- Project
  - Project ID
  - Project name
  - Project number
- Folder
  - Folder's policies are inherited by the project

    ![hierarchy](./screenshots/archi/structure.png) Source: GCP
