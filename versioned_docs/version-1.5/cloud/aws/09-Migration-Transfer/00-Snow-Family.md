# Snow Family

The Snow devices were rugged boxes AWS shipped to you. You loaded data onto one locally, then shipped it back, and AWS imported the data into S3. They made sense when the network was too slow or too expensive for the volume of data. Some models could also run EC2 instances and Lambda functions at disconnected sites.

:::note
The Snow family is being retired. Snowmobile and Snowcone are no longer offered. Snowball Edge Storage Optimized and Compute Optimized have been end of sale since **November 7, 2025** (closed to new customers). AWS ends support for Snowball devices in commercial Regions on **December 31, 2026**. For new projects, use [DataSync](./05-DataSync.md) over the internet or [Direct Connect](../04-Network/00-VPC.md). Other options are AWS Data Transfer Terminal (you bring your own drives to an AWS site), partner offline-transfer services, or AWS Outposts for compute at the edge.
:::

## What the devices were

| Device | Use |
|--------|-----|
| **Snowcone** | Small and portable (a few TB). Edge collection and IoT, could sync through DataSync |
| **Snowball Edge Storage Optimized** | Tens of TB per device. The usual pick for bulk migration into S3 |
| **Snowball Edge Compute Optimized** | Less storage, more vCPU and memory (optional GPU). Edge processing at remote sites |
| **Snowmobile** | A shipping container on a truck holding up to 100 PB. For exabyte-scale data center exits |

- Data on the devices was encrypted with KMS keys. The keys never stayed on the device.
- Devices were managed with AWS OpsHub (GUI) or the Snowball client.
- A device could import into S3 or export from it. To get data into Glacier, you imported into S3, then moved it with a lifecycle rule.

## When offline transfer is worth it

Work out how long the transfer would take over your link:

```text
days ≈ data_TB × 8,000,000 / (link_Mbps × utilisation × 86,400)
```

For example, 100 TB over 1 Gbps at 80% utilization takes about 12 days. If the network transfer takes longer than a week or so, or would saturate a link the business needs, shipping disks used to win. With Snowball going away, the usual answer now is a bigger link (Direct Connect), DataSync, or Data Transfer Terminal.
