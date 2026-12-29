---
title: Examples on AWS
---

# Terraform Examples on AWS

Three building blocks that come up in most AWS platforms: a network, a load-balanced web application, and a
Kubernetes cluster. The snippets assume the variables and locals from [Language](./02-language.md).

## A VPC with a public and a private subnet

The web server sits in a public subnet. The database sits in a private one: it can reach the internet through a
NAT gateway, but can't be reached from it.

```hcl
data "aws_availability_zones" "available" {
  state = "available"
}

resource "aws_vpc" "main" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  tags                 = { Name = "${local.name_prefix}-vpc" }
}

resource "aws_subnet" "public" {
  vpc_id            = aws_vpc.main.id
  cidr_block        = "10.0.0.0/24"
  availability_zone = data.aws_availability_zones.available.names[0]
  tags              = { Name = "${local.name_prefix}-public" }
}

resource "aws_subnet" "private" {
  vpc_id            = aws_vpc.main.id
  cidr_block        = "10.0.1.0/24"
  availability_zone = data.aws_availability_zones.available.names[0]
  tags              = { Name = "${local.name_prefix}-private" }
}

resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id
}

resource "aws_eip" "nat" {
  domain = "vpc"
}

resource "aws_nat_gateway" "main" {
  allocation_id = aws_eip.nat.id
  subnet_id     = aws_subnet.public.id
  depends_on    = [aws_internet_gateway.main]
}
```

What makes a subnet public or private is its route table: the default route goes to the internet gateway or to
the NAT gateway.

```hcl
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }
}

resource "aws_route_table" "private" {
  vpc_id = aws_vpc.main.id
  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = aws_nat_gateway.main.id
  }
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "private" {
  subnet_id      = aws_subnet.private.id
  route_table_id = aws_route_table.private.id
}
```

Security groups can refer to each other, so the database accepts connections from the web servers whatever their
IP addresses:

```hcl
resource "aws_security_group" "web" {
  name        = "${local.name_prefix}-web"
  description = "HTTPS from the internet"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "db" {
  name        = "${local.name_prefix}-db"
  description = "PostgreSQL from the web servers only"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.web.id]
  }
}
```

:::warning
Don't open SSH (port 22) to `0.0.0.0/0`, even for a test. Use Systems Manager Session Manager, which needs no open
port and no key pair.
:::

NAT gateways are billed by the hour and by the gigabyte. For S3 traffic, add a free gateway endpoint so it doesn't
go through the NAT. More on this in [VPC](../../cloud/aws/04-Network/00-VPC.md).

## A web application behind a load balancer

An Application Load Balancer receives the requests and spreads them over an Auto Scaling group:

```hcl
data "aws_ssm_parameter" "al2023" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
}

resource "aws_launch_template" "web" {
  name_prefix            = "${local.name_prefix}-web-"
  image_id               = data.aws_ssm_parameter.al2023.value
  instance_type          = "t3.micro"
  vpc_security_group_ids = [aws_security_group.instances.id]

  user_data = base64encode(templatefile("${path.module}/templates/startup.sh.tftpl", {
    bucket = module.website.bucket_name
  }))
}

resource "aws_autoscaling_group" "web" {
  desired_capacity    = 2
  min_size            = 2
  max_size            = 4
  vpc_zone_identifier = module.vpc.private_subnets
  target_group_arns   = [aws_lb_target_group.web.arn]
  health_check_type   = "ELB"

  launch_template {
    id      = aws_launch_template.web.id
    version = aws_launch_template.web.latest_version
  }
}

resource "aws_lb" "web" {
  name               = "${local.name_prefix}-web"
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb.id]
  subnets            = module.vpc.public_subnets
}

resource "aws_lb_target_group" "web" {
  name     = "${local.name_prefix}-web"
  port     = 80
  protocol = "HTTP"
  vpc_id   = module.vpc.vpc_id
}

resource "aws_lb_listener" "https" {
  load_balancer_arn = aws_lb.web.arn
  port              = 443
  protocol          = "HTTPS"
  certificate_arn   = var.certificate_arn

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.web.arn
  }
}
```

The startup script is a template. Terraform fills in `${bucket}` when it creates the launch template:

```bash title="templates/startup.sh.tftpl"
#!/bin/bash
dnf install -y nginx
aws s3 cp s3://${bucket}/website/index.html /usr/share/nginx/html/index.html
systemctl enable --now nginx
```

The instances need an IAM role (through an instance profile) that can read this bucket and nothing else. Avoid
`s3:*`.

## An EKS cluster

EKS needs two roles, one assumed by the control plane and one by the nodes:

```hcl
data "aws_iam_policy_document" "assume" {
  for_each = { cluster = "eks.amazonaws.com", node = "ec2.amazonaws.com" }

  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = [each.value]
    }
  }
}

resource "aws_iam_role" "cluster" {
  name               = "${local.name_prefix}-eks-cluster"
  assume_role_policy = data.aws_iam_policy_document.assume["cluster"].json
}

resource "aws_iam_role_policy_attachment" "cluster" {
  role       = aws_iam_role.cluster.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSClusterPolicy"
}

resource "aws_iam_role" "node" {
  name               = "${local.name_prefix}-eks-node"
  assume_role_policy = data.aws_iam_policy_document.assume["node"].json
}

resource "aws_iam_role_policy_attachment" "node" {
  for_each = toset([
    "AmazonEKSWorkerNodePolicy",
    "AmazonEKS_CNI_Policy",
    "AmazonEC2ContainerRegistryReadOnly",
  ])
  role       = aws_iam_role.node.name
  policy_arn = "arn:aws:iam::aws:policy/${each.key}"
}
```

```hcl
resource "aws_eks_cluster" "main" {
  name     = "${local.name_prefix}-eks"
  role_arn = aws_iam_role.cluster.arn

  vpc_config {
    subnet_ids = module.vpc.private_subnets
  }

  depends_on = [aws_iam_role_policy_attachment.cluster]
}

resource "aws_eks_node_group" "main" {
  cluster_name    = aws_eks_cluster.main.name
  node_group_name = "general"
  node_role_arn   = aws_iam_role.node.arn
  subnet_ids      = module.vpc.private_subnets
  instance_types  = ["t3.large"]

  scaling_config {
    desired_size = 2
    min_size     = 1
    max_size     = 3
  }

  # Policies must exist before the nodes, and be deleted after them.
  # Otherwise EKS can't clean up the instances and network interfaces.
  depends_on = [aws_iam_role_policy_attachment.node]
}
```

Connect to it, then remove it when you're done, because the control plane is billed by the hour even when empty:

```bash
aws eks update-kubeconfig --region eu-west-3 --name my-project-dev-eks
kubectl get nodes

terraform destroy
```

For production, the community module `terraform-aws-modules/eks/aws` also handles add-ons, access entries and Pod
Identity.
