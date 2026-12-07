# VPC Endpoints

- Reach AWS services over the private network instead of the public internet
- Scale horizontally and are redundant
- No IGW, NAT, etc. needed to reach AWS services
- Two types:
  - **Gateway**
    - Provisions a target that must be used in a route table
    - Only **S3** and **DynamoDB**
  - **Interface**
    - Provisions an ENI (private IP address) as the entry point; must attach a security group
    - Most AWS services
    - Also called **VPC PrivateLink**

![VPC endpoint](../01-Security/screenshots/endpoints.png)
