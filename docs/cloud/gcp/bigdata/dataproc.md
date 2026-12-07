# Dataproc

- Deploys on-demand, managed Hadoop and Spark clusters
- Connectors to Google services are already added (reduces administrator work)
- Other ecosystem tools can be installed via **initialization**
  - Initialization action: install tools like Kafka by giving the location of the bucket; when the cluster starts, it installs the tool
  - Bucket location: `gsutil ls gs://dataproc-initialization-actions`
- Create a cluster:

  ```bash
  gcloud dataproc clusters create [cluster_name] --zone [zone_name]
  ```

- Available connectors:
  - Spark, Hadoop `<=>` BigQuery, Cloud Storage, Bigtable
- Preemptible nodes (VMs)
  - Excellent low-cost worker nodes
  - Dataproc manages the entire leave/join process
- Access cluster
  - Master node is in the same zone from where gcloud is running `ssh [master-node-name]`
  - `gcloud compute ssh [master-node-name] --zone [zone_name]`
- Access via web GUI
  - Open firewall port to network
  - Use SOCKS proxy - does not expose firewall ports

## IAM

## Connect to Dataproc

- Open an SSH tunnel to a service like the YARN GUI `gcloud compute ssh ....`
- Connect to VM:
  - Generate an SSH key using `ssh-keygen ....`
- See: https://www.youtube.com/watch?v=6DD-vBdJJxk

## Monitoring and logs

- Use Cloud Logging and Cloud Monitoring
