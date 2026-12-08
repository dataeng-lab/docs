# Virtual Machines

Azure Virtual Machines are IaaS: Azure runs the hardware and hypervisor, and you get a server where you choose the OS, install software and manage everything above the hypervisor. Use VMs for lift-and-shift, software that needs full OS control, or workloads that don't fit App Service, Functions or containers.

## What you manage

- Azure: physical hosts, network, storage hardware, hypervisor.
- You: OS patching, software, configuration, firewall rules inside the OS, backups, and who can log in.
- Update Manager can schedule OS patching, but deciding when and testing the result is still your job.

## Images

- **Marketplace images:** Windows Server, Ubuntu, RHEL, SUSE and others, plus vendor appliances.
- **Custom images:** capture a configured VM so new VMs start from it.
- **Azure Compute Gallery:** stores and versions images and replicates them to other regions. Use it for "golden images" shared across subscriptions.

## Sizes

A size name reads like `Standard_D4s_v5`:

| Part | Meaning |
|---|---|
| `D` | Family |
| `4` | Number of vCPUs |
| `s` | Feature letters: `s` = supports Premium SSD, `a` = AMD, `p` = ARM, `d` = local temp disk, `m` = more memory |
| `v5` | Generation |

| Family | Use |
|---|---|
| B | Burstable: low baseline CPU with credits for bursts. Dev/test, small servers |
| D | General purpose |
| E | Memory optimized: databases, caches |
| F | Compute optimized: batch, web front ends |
| L | Storage optimized: high local disk throughput |
| M | Very large memory: SAP HANA |
| N | GPU: ML, rendering |
| H | HPC with fast interconnect |

You can resize a VM, but it usually restarts, and not every size is available in every region or zone.

## Disks

Every VM has an OS disk and can attach data disks (managed disks). Some sizes also have a local temporary disk that is lost when the VM moves host. See [Files and disks](../02-Storage/03-files-disks.md).

## Availability options

| Option | What it does | SLA |
|---|---|---|
| Single VM | One VM with Premium SSD or Ultra disks | 99.9% |
| Availability set | Spreads VMs across up to 3 fault domains (power and network) and up to 20 update domains (planned maintenance) in one datacenter | 99.95% |
| Availability zones | VMs in two or more zones of a region, each zone with its own power, cooling and network | 99.99% |
| Virtual Machine Scale Sets | Group of VMs you scale together, optionally spread across zones | Depends on how they're spread |

- An availability set protects against a rack or host failure, not a datacenter failure. Zones protect against a datacenter failure.
- A VM can't move into an availability set or zone after creation; you recreate it.

## Virtual Machine Scale Sets

- Run many VMs from the same configuration and scale them in and out.
- **Flexible orchestration** is the recommended mode: you can mix sizes, and the VMs are regular VMs you can manage individually. Uniform mode is the older, identical-VM model.
- **Autoscale** on metrics (CPU, queue length, custom metrics) or a schedule (for example, 10 VMs during business hours).
- **Scale-in policy** decides which VMs are removed first (default balances across zones, or oldest/newest first).
- A scale set doesn't create a load balancer for you. Put a Load Balancer or Application Gateway in front if traffic must be spread across the VMs. See [Load balancing](../04-Network/01-load-balancing.md).
- Automatic OS image upgrades and rolling upgrades keep instances up to date.

## Pricing

- **Pay-as-you-go:** per second, no commitment.
- **Reservations:** 1 or 3 years for a specific size family and region. Biggest discount for steady workloads.
- **Savings plans:** commit to an hourly spend for 1 or 3 years; applies across sizes and regions. More flexible, slightly smaller discount.
- **Spot VMs:** spare capacity at a large discount. Azure can evict them with 30 seconds' notice. Good for batch, CI and stateless jobs.
- **Azure Hybrid Benefit:** reuse existing Windows Server or SQL Server licenses (with Software Assurance) or RHEL/SUSE subscriptions.
- **Dedicated hosts:** a physical server just for you, for licensing or compliance.

### Stop vs deallocate

- **Stopped** (shut down inside the OS): the VM still holds its hardware, so compute is still billed.
- **Stopped (deallocated)** (stopped from the portal, CLI or API): compute billing stops. Disks are still billed, and a dynamic public IP may change.

## Configuration at boot

- **Custom data / cloud-init:** a script or cloud-init config passed at creation, run on first boot.
- **Extensions:** small agents installed by Azure, for example Custom Script Extension, Azure Monitor Agent, disk encryption, or Microsoft Defender.
- **Run Command:** run a script on a VM from the portal or CLI without logging in.

## Access

- Don't expose RDP (3389) or SSH (22) to the internet.
- **Azure Bastion:** RDP/SSH from the browser or native client over TLS, so the VM needs no public IP. See [Hybrid connectivity](../04-Network/02-hybrid-connectivity.md).
- **Just-in-time VM access** (Defender for Cloud): opens the port for a limited time, for a given source IP, on request.
- **Entra ID login** for Windows and Linux VMs, controlled with RBAC roles (Virtual Machine Administrator Login / User Login).
- Give the VM a **managed identity** so code on it can call Key Vault, Storage and other services without stored secrets. See [Entra ID](../01-Identity-Security/00-entra-id.md).

## Related services

### Azure Batch

Runs large parallel and HPC jobs on pools of VMs that Batch creates, scales and deletes. You define a pool, a job and tasks; Batch schedules the tasks on the nodes. You pay only for the VMs (Spot VMs work well here).

### Azure Virtual Desktop

Windows desktops and apps hosted in Azure, accessed from any device. It supports multi-session Windows 10/11, so several users share one VM. You manage the session host VMs; Microsoft manages the brokering and gateway.

### Service Fabric

A platform for microservices and stateful services, used inside many Azure services. For new container workloads, AKS or Container Apps are the usual choices.

## Gotchas

- New virtual networks have private subnets by default, so a new VM may have no internet access until you add a NAT Gateway or another outbound method. See [Virtual networks](../04-Network/00-vnet.md).
- The temporary disk (`D:` on Windows, `/mnt` on many Linux images) is wiped on redeploy or host moves. Never keep data there.
- Quotas are per region and per VM family. Request an increase before a big deployment.
