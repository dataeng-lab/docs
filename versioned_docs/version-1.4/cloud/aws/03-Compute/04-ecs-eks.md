# Elastic Container Service (ECS)

- A container packages code with all its dependencies, so the app runs quickly and reliably from one environment to another
- Two modes
  - **EC2 Mode**: you manage the EC2 instances
  - **Fargate Mode**: AWS manages them
- Integrates with ELB and IAM roles
- Easy to use

## Amazon ECS Fargate

- Fargate containers mean the least disruptive changes and the least overhead managing compute

## ECS Service Auto Scaling

- Automatically raises/lowers the desired number of ECS tasks
- Uses AWS Application Auto Scaling, on:
  - ECS Service Average CPU Utilization
  - ECS Service Average Memory Utilization (scale on RAM)
  - ALB Request Count Per Target (metric from the ALB)

- **Target Tracking:** keep a CloudWatch metric at a target value
- **Step Scaling:** scale on a given CloudWatch alarm
- **Scheduled Scaling:** scale at a given date/time (predictable changes)

## EKS Distro

- Amazon EKS is built on EKS Distro, so you can use the same practices and processes on-premises that EKS uses in AWS
