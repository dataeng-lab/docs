# Containers: ECS, EKS and Fargate

A container packages an application with its dependencies, so it runs the same way on a laptop and in production. On AWS you store images in **ECR**, and run them with **ECS** (AWS's own orchestrator) or **EKS** (managed Kubernetes). Either one can run containers on EC2 instances you manage or on **Fargate**, where AWS runs the servers.

## ECS (Elastic Container Service)

ECS is simpler than Kubernetes and integrates natively with AWS services. It is a good default if you don't need Kubernetes.

### Concepts

- **Cluster**: a logical group of capacity (EC2 instances, Fargate, or both).
- **Task definition**: a JSON blueprint for one or more containers: image, CPU and memory, ports, environment variables, secrets, volumes, logging and IAM roles.
- **Task**: a running instance of a task definition. Use standalone tasks for batch jobs.
- **Service**: keeps N tasks running, replaces failed ones, does rolling or blue/green deployments, and registers tasks with a load balancer.
- **Capacity providers** decide where tasks run: an Auto Scaling group of EC2 instances, Fargate or Fargate Spot, with weights between them.

### Launch types

- **EC2**: tasks run on container instances in your cluster. You manage and patch them, but get GPUs, any instance type and the lowest cost at high, steady usage.
- **Fargate**: no instances. You set CPU and memory per task and pay for that. Least operational work.
- **ECS Anywhere**: run tasks on your own servers, managed from ECS.

### IAM roles

- **Task execution role**: used by the ECS agent to pull images from ECR, fetch secrets and write logs to CloudWatch.
- **Task role**: used by your application code to call AWS services (S3, DynamoDB, ...). Give each service its own role.

### Load balancing

- An **ALB** routes HTTP traffic to tasks, using paths or host names to share one ALB between several services. ECS uses dynamic host ports, so several tasks can run on the same instance.
- Use an **NLB** for TCP/UDP or very high throughput.

### Service auto scaling

Service auto scaling changes the desired number of tasks through Application Auto Scaling. Common metrics:

- Average CPU utilization of the service
- Average memory utilization of the service
- ALB request count per target

Policies:

- **Target tracking**: keep a metric at a target value.
- **Step scaling**: scale by steps when a CloudWatch alarm fires.
- **Scheduled scaling**: change capacity at given dates and times.

On the EC2 launch type, scaling tasks isn't enough: the cluster also needs enough instances. Use an ASG capacity provider with **managed scaling**, which adds instances when tasks can't be placed.

## ECR (Elastic Container Registry)

- Private registries per account and Region, plus **ECR Public**.
- Access is controlled with IAM and repository policies. Pulls from the same Region over a VPC endpoint avoid NAT costs.
- **Image scanning**: basic scanning, or enhanced continuous scanning with Amazon Inspector.
- **Lifecycle policies** delete old or untagged images.
- Cross-Region and cross-account replication. Pull-through cache for public registries (Docker Hub, Quay, GitHub).

## EKS (Elastic Kubernetes Service)

EKS runs the Kubernetes control plane for you (API server, etcd) across several AZs. You use standard Kubernetes tooling (`kubectl`, Helm), so manifests are portable to other clouds and on-premises.

### Where pods run

- **Managed node groups**: EC2 instances in an ASG that EKS creates and updates for you.
- **Self-managed nodes**: your own EC2 instances, for custom AMIs or special setups.
- **Karpenter**: an open-source autoscaler that launches the right instance for pending pods. Common on EKS.
- **Fargate**: each pod runs in its own managed micro-VM. No DaemonSets or GPUs.
- **EKS Auto Mode**: AWS also manages the nodes, autoscaling, load balancing and storage add-ons. The closest EKS gets to "just run my pods".

### Permissions for pods

- **EKS Pod Identity** (recommended) or **IRSA** (IAM Roles for Service Accounts, through OIDC): map a Kubernetes service account to an IAM role, so each pod gets only the permissions it needs.
- Users and roles access the cluster through **access entries** (or the older `aws-auth` ConfigMap) mapped to Kubernetes RBAC.

### Add-ons and integrations

- Managed add-ons: VPC CNI (pods get VPC IP addresses), CoreDNS, kube-proxy, EBS and EFS CSI drivers.
- **AWS Load Balancer Controller** creates ALBs for Ingress objects and NLBs for Services.
- **EKS Anywhere** runs EKS-compatible clusters on your own hardware. **EKS Distro** is the Kubernetes distribution EKS uses, available for you to run yourself.

## Which one to pick

| You want | Pick |
|---|---|
| Simplest container platform, deep AWS integration | ECS on Fargate |
| Lowest cost at large, steady scale, GPUs or special instances | ECS or EKS on EC2 (with Spot where possible) |
| Kubernetes APIs, its ecosystem (Helm, operators, Spark on Kubernetes), portability | EKS |
| No servers and no cluster | Fargate (with ECS or EKS) or App Runner |

Fargate isn't an orchestrator. It is a compute option for ECS and EKS.

## App Runner

App Runner deploys a web app or API from a container image or source repository, with HTTPS, load balancing and autoscaling built in. There is no cluster, task definition or load balancer to configure, but you get less control than with ECS. It suits simple web services and internal tools.
