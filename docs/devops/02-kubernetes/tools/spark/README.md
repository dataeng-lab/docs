---
title: Spark on Kubernetes
---

# Spark on Kubernetes

Spark can use Kubernetes as its cluster manager, instead of YARN. `spark-submit` creates a **driver** Pod, the
driver asks for **executor** Pods, and they disappear when the job ends. For how the driver and executors work
together, see [Spark architecture](../../../../data/04-apache-spark/02-architecture.md).

**Why use it:** one platform for Spark and everything else, a separate image (so a separate Spark and Python
version) per job, and no permanent Spark cluster to pay for.

## 1. Let the driver create Pods

```bash
kubectl create namespace spark
kubectl create serviceaccount spark -n spark
kubectl create rolebinding spark-edit \
    --clusterrole=edit --serviceaccount=spark:spark -n spark
```

## 2. Submit a job

```bash
K8S_API=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')

./bin/spark-submit \
    --master "k8s://${K8S_API}" \
    --deploy-mode cluster \
    --name spark-pi \
    --class org.apache.spark.examples.SparkPi \
    --conf spark.kubernetes.namespace=spark \
    --conf spark.kubernetes.authenticate.driver.serviceAccountName=spark \
    --conf spark.kubernetes.container.image=apache/spark:3.5.1 \
    --conf spark.executor.instances=3 \
    --conf spark.executor.memory=2g \
    --conf spark.executor.cores=1 \
    local:///opt/spark/examples/jars/spark-examples_2.12-3.5.1.jar 1000
```

`local://` means that the file is already in the image. Jobs can also be read from object storage with `s3a://` or
`gs://`.

```bash
kubectl get pods -n spark -w
kubectl logs -n spark -l spark-role=driver -f
kubectl port-forward -n spark DRIVER_POD 4040:4040      # the Spark UI
```

The driver Pod stays in the `Completed` state, so you can still read its logs. Clean them up regularly.

## What to configure

- **Memory.** The Pod gets the executor memory plus an overhead (`spark.executor.memoryOverhead`). PySpark runs
  outside the JVM, so it needs more of it. A Pod that ends `OOMKilled` usually needs more overhead, not more heap.
- **Dynamic allocation.** Spark on Kubernetes has no external shuffle service, so turn on tracking too:
  `spark.dynamicAllocation.enabled=true` and `spark.dynamicAllocation.shuffleTracking.enabled=true`.
- **Shuffle disks.** Use nodes with local SSDs and mount them for shuffle files. Slow disks are a common cause of
  slow jobs.
- **Spot nodes.** Executors can be replaced, the driver can't. Use a pod template with
  [tolerations](../../04-scheduler/taint-tolerations.md#taints-and-tolerations) to put only executors on Spot nodes.
- **Data access.** Link the `spark` service account to a cloud role instead of passing access keys. Values given
  with `--conf` can show up in the Spark UI and in process listings.
- **History.** The UI goes away with the driver. Write event logs to object storage and run a Spark History Server.

## Run it from a manifest

With the **Spark Operator**, a job is a Kubernetes object, so it can live in Git and be deployed like the rest:

```yaml title="spark-pi.yaml"
apiVersion: sparkoperator.k8s.io/v1beta2
kind: SparkApplication
metadata:
  name: spark-pi
  namespace: spark
spec:
  type: Scala
  mode: cluster
  image: apache/spark:3.5.1
  mainClass: org.apache.spark.examples.SparkPi
  mainApplicationFile: local:///opt/spark/examples/jars/spark-examples_2.12-3.5.1.jar
  sparkVersion: 3.5.1
  restartPolicy:
    type: Never
  driver:
    cores: 1
    memory: 1g
    serviceAccount: spark
  executor:
    instances: 3
    cores: 1
    memory: 2g
```

Airflow can submit it with the `SparkKubernetesOperator` and wait for the result. When many jobs share a cluster,
add a queue such as Apache YuniKorn or Kueue. Otherwise, several drivers can start, take all the room, and leave
none for their executors.
