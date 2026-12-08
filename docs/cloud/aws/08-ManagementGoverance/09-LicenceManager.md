# AWS License Manager

License Manager tracks software licenses you bring to AWS (BYOL), such as Windows Server, SQL Server, Oracle or SAP, so you stay within what you've bought.

- **License configurations**: describe the license terms (count by vCPU, core, socket or instance) and whether limits are hard (block launches) or soft (alert only).
- **Enforcement**: attach configurations to AMIs or launch templates so EC2 launches count against them.
- **Dedicated Hosts**: host resource groups let License Manager allocate and release Dedicated Hosts for licenses tied to physical cores.
- **Discovery**: uses Systems Manager inventory to find software installed on instances and on-premises servers.
- **Cross-account**: share configurations through RAM and view usage across an organization.
- Software vendors can also distribute licenses through License Manager (for example, AWS Marketplace purchases).
