"""Airflow DAG that creates a Dataproc cluster, runs the Hadoop wordcount
example, and deletes the cluster even if the job fails.

Written for Airflow 2 with the Google provider package
(apache-airflow-providers-google), as used by Managed Service for Apache
Airflow (Cloud Composer).

The DAG reads three Airflow variables:
* gcp_project - project that hosts the Dataproc cluster.
* gce_zone    - Compute Engine zone for the cluster, e.g. us-central1-a.
* gcs_bucket  - bucket URI for the job output, e.g. gs://my-bucket.
"""

import datetime

from airflow import models
from airflow.providers.google.cloud.operators.dataproc import (
    DataprocCreateClusterOperator,
    DataprocDeleteClusterOperator,
    DataprocSubmitJobOperator,
)
from airflow.utils.trigger_rule import TriggerRule

PROJECT_ID = "{{ var.value.gcp_project }}"
REGION = "us-central1"
# One cluster per run, named after the logical date.
CLUSTER_NAME = "composer-hadoop-tutorial-cluster-{{ ds_nodash }}"

# Hadoop wordcount example, present on every Dataproc image.
WORDCOUNT_JAR = "file:///usr/lib/hadoop-mapreduce/hadoop-mapreduce-examples.jar"
# Output folder per run, e.g. gs://my-bucket/wordcount/20260101T000000/
OUTPUT_DIR = "{{ var.value.gcs_bucket }}/wordcount/{{ ts_nodash }}/"

CLUSTER_CONFIG = {
    "gce_cluster_config": {"zone_uri": "{{ var.value.gce_zone }}"},
    "master_config": {"num_instances": 1, "machine_type_uri": "n2-standard-2"},
    "worker_config": {"num_instances": 2, "machine_type_uri": "n2-standard-2"},
    "software_config": {"image_version": "2.2-debian12"},
}

HADOOP_JOB = {
    "reference": {"project_id": PROJECT_ID},
    "placement": {"cluster_name": CLUSTER_NAME},
    "hadoop_job": {
        "main_jar_file_uri": WORDCOUNT_JAR,
        "args": ["wordcount", "gs://pub/shakespeare/rose.txt", OUTPUT_DIR],
    },
}

default_args = {
    # If a task fails, retry it once after 5 minutes.
    "retries": 1,
    "retry_delay": datetime.timedelta(minutes=5),
}

with models.DAG(
    dag_id="composer_sample_quickstart",
    start_date=datetime.datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    default_args=default_args,
) as dag:
    create_dataproc_cluster = DataprocCreateClusterOperator(
        task_id="create_dataproc_cluster",
        project_id=PROJECT_ID,
        region=REGION,
        cluster_name=CLUSTER_NAME,
        cluster_config=CLUSTER_CONFIG,
    )

    run_dataproc_hadoop = DataprocSubmitJobOperator(
        task_id="run_dataproc_hadoop",
        project_id=PROJECT_ID,
        region=REGION,
        job=HADOOP_JOB,
    )

    delete_dataproc_cluster = DataprocDeleteClusterOperator(
        task_id="delete_dataproc_cluster",
        project_id=PROJECT_ID,
        region=REGION,
        cluster_name=CLUSTER_NAME,
        # ALL_DONE deletes the cluster even when the job fails, so a failed
        # run doesn't leave a cluster running and billing.
        trigger_rule=TriggerRule.ALL_DONE,
    )

    create_dataproc_cluster >> run_dataproc_hadoop >> delete_dataproc_cluster
