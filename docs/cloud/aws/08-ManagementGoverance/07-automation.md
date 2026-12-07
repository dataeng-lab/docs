# Automation

## CloudFormation

- Declarative language, JSON or YAML
- Hard-coded IDs, especially AMIs, can make templates fail to create
- **Parameters**: inputs passed at runtime
- **Mappings**: lookup table (e.g. AMI by region)
- **Conditions**: decide whether resources are created or properties assigned

## Elastic Beanstalk

- Deploy and manage apps quickly without learning the underlying infrastructure
- Less management complexity, without restricting choice or control
- Upload your app; Beanstalk handles capacity provisioning, load balancing, scaling and health monitoring
- On deploy, builds the selected platform version and provisions AWS resources (e.g. EC2 instances) to run the app
- Supports Go, Java, .NET, Node.js, PHP, Python and Ruby

## AWS Systems Manager

- Automation documents
- Parameter Store
- Session Manager
