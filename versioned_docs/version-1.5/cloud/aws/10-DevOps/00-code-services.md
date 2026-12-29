# CI/CD services

AWS has a set of "Code" services that together form a CI/CD toolchain: a Git host, a build service, a deployment service and a pipeline that connects them. They integrate with IAM and run without servers to manage. Many teams use GitHub or GitLab for source code and CI, and still use CodeDeploy or CodePipeline for the deployment part.

## CodeCommit

- Managed private Git repositories, with access controlled through IAM.

:::note
AWS closed CodeCommit to new customers in July 2024, then reversed the decision. It returned to general availability on November 24, 2025, so new accounts can create repositories again.
:::

## CodeBuild

- Managed build service: runs the commands in a `buildspec.yml` inside a container, then exits.
- Billed per minute of build time. No build servers to maintain.
- Uses AWS-provided images or your own, and caches dependencies in S3 or locally.
- Can run inside a VPC to reach private resources, and can serve as a self-hosted runner for GitHub Actions.

```yaml
version: 0.2
phases:
  install:
    runtime-versions:
      python: 3.12
  build:
    commands:
      - pip install -r requirements.txt
      - pytest
artifacts:
  files:
    - '**/*'
```

## CodeDeploy

CodeDeploy automates deployments and can roll them back automatically when a CloudWatch alarm fires.

| Target | Deployment types |
|---|---|
| EC2 and on-premises servers (CodeDeploy agent, `appspec.yml`) | **In-place**: update instances in batches. **Blue/green**: new instances behind the load balancer, then switch |
| Lambda | Shift traffic between alias versions: all at once, canary (for example 10 % for 5 minutes) or linear |
| ECS | Blue/green between two target groups behind an ALB or NLB, with canary or linear traffic shifting |

## CodePipeline

- Orchestrates the release process as stages (Source → Build → Test → Deploy) made of actions.
- Sources: CodeCommit, GitHub, GitLab or Bitbucket (through CodeConnections), S3 or ECR.
- Actions: CodeBuild, CodeDeploy, CloudFormation, ECS, Elastic Beanstalk, Lambda, manual approval, Step Functions.
- Artifacts pass between stages through an S3 bucket.

Typical pipeline for a containerized service:

1. A push to `main` on GitHub triggers the pipeline.
2. CodeBuild runs the tests, builds the image and pushes it to ECR.
3. A CloudFormation or CDK action deploys to staging.
4. A manual approval step.
5. CodeDeploy does a blue/green deployment to production on ECS.

## CodeArtifact

- Managed package repository for npm, PyPI, Maven, NuGet, Cargo and others.
- Proxies and caches public registries, and holds your private packages, with access controlled through IAM.

## CodeCatalyst

:::note
Amazon CodeCatalyst has been in maintenance since November 7, 2025: existing users can keep using it, but new customers can't sign up. Use CodePipeline, CodeBuild and CodeCommit, or GitHub/GitLab, instead.
:::

## Infrastructure as code

- **CloudFormation**: AWS's declarative IaC service (JSON or YAML templates and stacks). See [Automation](../08-ManagementGoverance/07-automation.md).
- **CDK (Cloud Development Kit)**: define infrastructure in TypeScript, Python, Java, C# or Go. It is synthesized into CloudFormation templates, so you get loops, classes and reusable constructs on top of CloudFormation's deployment engine.
- **SAM (Serverless Application Model)**: a CloudFormation extension with shorter syntax for Lambda, API Gateway and DynamoDB, plus a CLI to build, test locally and deploy.
- Terraform is a common non-AWS alternative.
