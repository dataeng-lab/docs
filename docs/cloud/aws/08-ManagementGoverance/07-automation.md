# Automation

Ways to create and operate infrastructure without clicking through the console: CloudFormation for infrastructure as code, Elastic Beanstalk for running an app without designing the infrastructure, and Systems Manager for operating instances at scale.

## CloudFormation

CloudFormation creates and updates AWS resources from a declarative template (YAML or JSON). You describe the end state; CloudFormation works out the order and the API calls.

### Core concepts

- **Template**: the file describing resources.
- **Stack**: one deployed instance of a template. Deleting the stack deletes its resources.
- **Change set**: a preview of what an update will add, modify or replace, before you run it.
- **StackSets**: deploy the same stack to many accounts and Regions, often across an organization.
- **Drift detection**: finds resources changed outside CloudFormation.
- **Rollback**: if creation or an update fails, CloudFormation returns the stack to the last working state.

### Template sections

- **Parameters**: inputs given at deploy time (environment name, instance size).
- **Mappings**: static lookup tables (for example, values by Region).
- **Conditions**: create resources or set properties only in some cases (`IsProd`).
- **Resources**: the only required section.
- **Outputs**: values to display or **export** so other stacks can import them with `Fn::ImportValue`.

Intrinsic functions you'll use all the time: `Ref` (a parameter's value or a resource's ID), `Fn::GetAtt` (a resource attribute such as an ARN), `Fn::Sub` (string interpolation).

```yaml
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  Env:
    Type: String
    AllowedValues: [dev, prod]
Resources:
  DataBucket:
    Type: AWS::S3::Bucket
    DeletionPolicy: Retain
    Properties:
      BucketName: !Sub "my-data-${Env}-${AWS::AccountId}"
      VersioningConfiguration:
        Status: Enabled
Outputs:
  BucketArn:
    Value: !GetAtt DataBucket.Arn
```

### Practical advice

- Set `DeletionPolicy: Retain` or `Snapshot` on stateful resources (buckets, databases) so deleting a stack doesn't delete the data.
- Don't hard-code AMI IDs: they differ per Region and go stale. Use the public SSM parameter for the latest AMI as a parameter type, for example `AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>`.
- Review change sets for "Replacement: True" before updating anything that holds data.

The CDK and SAM generate CloudFormation from code or a shorter syntax; see [developer tools](../10-DevOps/00-code-services.md).

## Elastic Beanstalk

Beanstalk runs a web app or worker for you. You upload code (or a Docker image), and it provisions EC2 instances, an Auto Scaling group, a load balancer and monitoring, then handles deployments.

- Platforms: Java, .NET, Node.js, Python, Ruby, PHP, Go, Docker.
- You still see and can tune the underlying resources; it's not a black box.
- **Environment types**: web server (behind a load balancer) or worker (pulls jobs from an SQS queue).
- **Deployment policies**:

| Policy | Downtime | Notes |
|---|---|---|
| All at once | Yes | Fastest; for dev |
| Rolling | No | Runs at reduced capacity during the deploy |
| Rolling with additional batch | No | Adds a batch first to keep full capacity |
| Immutable | No | New instances in a temporary ASG; easy rollback |
| Traffic splitting | No | Canary: send a percentage of traffic to the new version |
| Blue/green | No | Deploy a second environment, then swap environment URLs |

Good for getting a standard app running fast. For more control, use ECS, EKS or CloudFormation directly.

## AWS Systems Manager

A set of tools for operating EC2 instances and on-premises servers. Machines need the **SSM Agent** (preinstalled on Amazon Linux and many AWS AMIs) and an IAM role with the `AmazonSSMManagedInstanceCore` policy.

- **Session Manager**: shell access from the console or CLI with no SSH keys, bastion or open inbound port. Sessions can be logged to S3 or CloudWatch.
- **Run Command**: run a script on many instances at once, selected by tag.
- **Patch Manager**: scan and patch on a schedule using patch baselines.
- **Parameter Store**: configuration values and secrets (see [security services](../01-Security/08-common-security-tools.md)).
- **Automation**: runbooks for multi-step operations (create an AMI, restart a service, remediate a Config rule).
- **State Manager**: keep instances in a defined state (agent installed, setting applied).
- **Inventory** and **Fleet Manager**: see installed software and manage instances from the console.

:::note
Systems Manager Change Manager and Incident Manager have been closed to new customers since November 7, 2025.
:::
